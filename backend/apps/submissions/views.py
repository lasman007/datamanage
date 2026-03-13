"""Submission views with staging CRUD, submit/approve/reject, CSV, validation."""
from django.http import HttpResponse
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.core.mixins import AgencyScopedQuerySetMixin
from apps.accounts.permissions import CanSubmitData, CanApproveData, IsNationalAdmin
from .models import (
    Submission,
    StagingMLEnforcement, StagingSTRStatistics, StagingAssetRecovery,
    StagingRegisteredEntities, StagingInspections, StagingInfractions,
    StagingSanctions, StagingUnlicensedEntities, StagingOutreachTraining,
    StagingFitProperTests, StagingSupervisoryInfoExchange,
)
from .serializers import (
    SubmissionListSerializer, SubmissionCreateSerializer,
    STAGING_SERIALIZERS, SUPERVISORY_SERIALIZERS,
)

STAGING_MODELS = {
    "ml_enforcement": StagingMLEnforcement,
    "str_statistics": StagingSTRStatistics,
    "asset_recovery": StagingAssetRecovery,
}

SUPERVISORY_MODELS = {
    "registered_entities": StagingRegisteredEntities,
    "inspections": StagingInspections,
    "infractions": StagingInfractions,
    "sanctions": StagingSanctions,
    "unlicensed_entities": StagingUnlicensedEntities,
    "outreach_training": StagingOutreachTraining,
    "fit_proper_tests": StagingFitProperTests,
    "info_exchange": StagingSupervisoryInfoExchange,
}


class SubmissionViewSet(AgencyScopedQuerySetMixin, viewsets.ModelViewSet):
    queryset = Submission.objects.select_related(
        "agency", "reporting_month", "submitted_by", "reviewed_by",
    )
    filterset_fields = ["status", "fact_type", "agency", "reporting_month"]
    ordering_fields = ["created_at", "submitted_at", "status"]
    search_fields = ["agency__name", "agency__abbreviation"]

    def get_serializer_class(self):
        if self.action == "create":
            return SubmissionCreateSerializer
        return SubmissionListSerializer

    def get_permissions(self):
        if self.action == "create":
            return [IsAuthenticated(), CanSubmitData()]
        if self.action in ("approve", "reject"):
            return [IsAuthenticated(), CanApproveData()]
        if self.action == "destroy":
            return [IsAuthenticated(), IsNationalAdmin()]
        return [IsAuthenticated()]

    # ── Staging CRUD ──────────────────────────────────────────────

    @action(detail=True, methods=["get", "post"], url_path="staging")
    def staging(self, request, pk=None):
        submission = self.get_object()

        # Supervisory submissions route by sub_table query param
        if submission.fact_type == "supervisory_statistics":
            sub_table = request.query_params.get("sub_table", "registered_entities")
            if sub_table not in SUPERVISORY_MODELS:
                return Response(
                    {"detail": f"Unknown sub_table '{sub_table}'. Valid options: {list(SUPERVISORY_MODELS.keys())}"},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            model = SUPERVISORY_MODELS[sub_table]
            serializer_class = SUPERVISORY_SERIALIZERS[sub_table]
        else:
            fact_type = submission.fact_type
            if fact_type not in STAGING_MODELS:
                return Response(
                    {"detail": f"Unknown fact_type '{fact_type}'"},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            model = STAGING_MODELS[fact_type]
            serializer_class = STAGING_SERIALIZERS[fact_type]

        if request.method == "GET":
            rows = model.objects.filter(submission=submission)
            return Response(serializer_class(rows, many=True).data)

        # POST — create new row
        if submission.status != "draft":
            return Response(
                {"detail": "Can only add data to draft submissions."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        max_row = (
            model.objects.filter(submission=submission)
            .order_by("-row_number")
            .values_list("row_number", flat=True)
            .first() or 0
        )
        serializer = serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(submission=submission, row_number=max_row + 1)
        submission.row_count = model.objects.filter(submission=submission).count()
        submission.save(update_fields=["row_count"])
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(
        detail=True,
        methods=["put", "delete"],
        url_path=r"staging/(?P<row_pk>[0-9]+)",
    )
    def staging_detail(self, request, pk=None, row_pk=None):
        submission = self.get_object()
        if submission.status != "draft":
            return Response(
                {"detail": "Can only modify draft submissions."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if submission.fact_type == "supervisory_statistics":
            sub_table = request.query_params.get("sub_table", "registered_entities")
            if sub_table not in SUPERVISORY_MODELS:
                return Response(
                    {"detail": f"Unknown sub_table '{sub_table}'"},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            model = SUPERVISORY_MODELS[sub_table]
            serializer_class = SUPERVISORY_SERIALIZERS[sub_table]
        else:
            model = STAGING_MODELS[submission.fact_type]
            serializer_class = STAGING_SERIALIZERS[submission.fact_type]

        try:
            row = model.objects.get(pk=row_pk, submission=submission)
        except model.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)

        if request.method == "PUT":
            serializer = serializer_class(row, data=request.data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(serializer.data)

        row.delete()
        submission.row_count = model.objects.filter(submission=submission).count()
        submission.save(update_fields=["row_count"])
        return Response(status=status.HTTP_204_NO_CONTENT)

    # ── Workflow actions ──────────────────────────────────────────

    @action(detail=True, methods=["post"])
    def validate(self, request, pk=None):
        submission = self.get_object()
        import apps.validation.rules  # noqa: F401
        from apps.validation.engine import ValidatorRegistry
        validator = ValidatorRegistry.get(submission.fact_type)
        is_valid, errors = validator.validate(submission)
        model = STAGING_MODELS.get(submission.fact_type)
        submission.validation_passed = is_valid
        if model:
            submission.row_count = model.objects.filter(submission=submission).count()
        submission.save(update_fields=["validation_passed", "row_count"])
        return Response({"valid": is_valid, "errors": errors})

    @action(detail=True, methods=["post"])
    def submit(self, request, pk=None):
        submission = self.get_object()
        import apps.validation.rules  # noqa: F401
        from apps.validation.engine import ValidatorRegistry
        validator = ValidatorRegistry.get(submission.fact_type)
        is_valid, errors = validator.validate(submission)
        submission.validation_passed = is_valid
        if not is_valid:
            submission.save(update_fields=["validation_passed"])
            return Response(
                {"detail": "Validation failed.", "errors": errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            submission.submit()
        except Exception as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        submission.submitted_by = request.user
        submission.submitted_at = timezone.now()
        submission.save()
        return Response(SubmissionListSerializer(submission).data)

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        submission = self.get_object()
        try:
            submission.approve()
        except Exception as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        submission.reviewed_by = request.user
        submission.reviewed_at = timezone.now()
        submission.review_notes = request.data.get("review_notes", "")
        submission.save()
        from apps.warehouse.etl import ETLRegistry
        ETLRegistry.load(submission)
        return Response(SubmissionListSerializer(submission).data)

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        submission = self.get_object()
        review_notes = request.data.get("review_notes", "")
        if not review_notes:
            return Response(
                {"detail": "review_notes is required for rejection."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            submission.reject()
        except Exception as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        submission.reviewed_by = request.user
        submission.reviewed_at = timezone.now()
        submission.review_notes = review_notes
        submission.save()
        return Response(SubmissionListSerializer(submission).data)

    # ── CSV ───────────────────────────────────────────────────────

    @action(detail=True, methods=["post"], url_path="upload-csv")
    def upload_csv(self, request, pk=None):
        submission = self.get_object()
        if submission.status != "draft":
            return Response(
                {"detail": "Can only upload CSV to draft submissions."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        csv_file = request.FILES.get("file")
        if not csv_file:
            return Response(
                {"detail": "No file provided."}, status=status.HTTP_400_BAD_REQUEST
            )
        from .csv_parser import parse_csv
        rows_parsed, errors = parse_csv(csv_file, submission)
        return Response({"rows_parsed": rows_parsed, "errors": errors})

    @action(detail=False, methods=["get"], url_path=r"csv-template/(?P<fact_type>[a-z_]+)")
    def csv_template(self, request, fact_type=None):
        from .csv_templates import generate_template
        try:
            content, filename = generate_template(fact_type)
        except ValueError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        response = HttpResponse(content, content_type="text/csv")
        response["Content-Disposition"] = f'attachment; filename="{filename}"'
        return response

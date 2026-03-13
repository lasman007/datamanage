-- ============================================================
-- SQL Server Row-Level Security (RLS) for AML/CFT Portal
-- Defense-in-depth: supplements Django ORM agency scoping
-- ============================================================

-- 1. Create schema for security functions
IF NOT EXISTS (SELECT * FROM sys.schemas WHERE name = 'Security')
    EXEC('CREATE SCHEMA Security');
GO

-- 2. Security predicate function
-- Checks SESSION_CONTEXT for agency_id and user_role
CREATE OR ALTER FUNCTION Security.fn_agency_predicate(
    @agency_id INT
)
RETURNS TABLE
WITH SCHEMABINDING
AS
RETURN SELECT 1 AS fn_result
WHERE
    -- National admins see all data
    CAST(SESSION_CONTEXT(N'user_role') AS NVARCHAR(20)) = N'national_admin'
    OR
    -- Other users see only their agency's data
    @agency_id = CAST(SESSION_CONTEXT(N'agency_id') AS INT);
GO

-- 3. Apply RLS policies to fact tables
-- fact_ml_enforcement
IF EXISTS (SELECT * FROM sys.security_policies WHERE name = 'FactMLEnforcementPolicy')
    DROP SECURITY POLICY Security.FactMLEnforcementPolicy;
GO

CREATE SECURITY POLICY Security.FactMLEnforcementPolicy
    ADD FILTER PREDICATE Security.fn_agency_predicate(agency_id) ON dbo.fact_ml_enforcement,
    ADD BLOCK PREDICATE Security.fn_agency_predicate(agency_id) ON dbo.fact_ml_enforcement
WITH (STATE = ON);
GO

-- fact_str_statistics
IF EXISTS (SELECT * FROM sys.security_policies WHERE name = 'FactSTRStatisticsPolicy')
    DROP SECURITY POLICY Security.FactSTRStatisticsPolicy;
GO

CREATE SECURITY POLICY Security.FactSTRStatisticsPolicy
    ADD FILTER PREDICATE Security.fn_agency_predicate(agency_id) ON dbo.fact_str_statistics,
    ADD BLOCK PREDICATE Security.fn_agency_predicate(agency_id) ON dbo.fact_str_statistics
WITH (STATE = ON);
GO

-- fact_asset_recovery
IF EXISTS (SELECT * FROM sys.security_policies WHERE name = 'FactAssetRecoveryPolicy')
    DROP SECURITY POLICY Security.FactAssetRecoveryPolicy;
GO

CREATE SECURITY POLICY Security.FactAssetRecoveryPolicy
    ADD FILTER PREDICATE Security.fn_agency_predicate(agency_id) ON dbo.fact_asset_recovery,
    ADD BLOCK PREDICATE Security.fn_agency_predicate(agency_id) ON dbo.fact_asset_recovery
WITH (STATE = ON);
GO

-- submission table
IF EXISTS (SELECT * FROM sys.security_policies WHERE name = 'SubmissionPolicy')
    DROP SECURITY POLICY Security.SubmissionPolicy;
GO

CREATE SECURITY POLICY Security.SubmissionPolicy
    ADD FILTER PREDICATE Security.fn_agency_predicate(agency_id) ON dbo.submission,
    ADD BLOCK PREDICATE Security.fn_agency_predicate(agency_id) ON dbo.submission
WITH (STATE = ON);
GO

-- staging tables
IF EXISTS (SELECT * FROM sys.security_policies WHERE name = 'StagingMLPolicy')
    DROP SECURITY POLICY Security.StagingMLPolicy;
GO

-- Note: Staging tables reference submission.agency_id through a join,
-- so RLS is applied at the submission level which cascades via Django ORM.
-- Direct RLS on staging would require denormalizing agency_id into staging tables.

PRINT 'RLS policies applied successfully.';
GO

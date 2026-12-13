-- TAU-only DEV tasks; retain historical JARVIS/FRIDAY jobs and allow new TAU jobs.
ALTER TABLE intelligence_jobs DROP CONSTRAINT IF EXISTS intelligence_jobs_profile_check;
ALTER TABLE intelligence_jobs ADD CONSTRAINT intelligence_jobs_profile_check
    CHECK (profile IN ('jarvis','friday','tau'));

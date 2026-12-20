-- Apply before deploying code that records partial AI usage.
BEGIN;
ALTER TABLE ai_usage_records
    ALTER COLUMN input_tokens DROP NOT NULL,
    ALTER COLUMN output_tokens DROP NOT NULL,
    ALTER COLUMN total_tokens DROP NOT NULL;
COMMIT;

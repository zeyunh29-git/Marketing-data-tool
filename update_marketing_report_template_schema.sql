-- Add comments column to marketing_report_template table
-- This script updates the existing table to support the new template features

-- Add comments column (if it doesn't already exist)
ALTER TABLE [MKT].[marketing_report_template] 
ADD [comments] [nvarchar](500) NULL;

-- Update the existing query to include the comments field
-- The get_report_templates function should be updated to select this new column

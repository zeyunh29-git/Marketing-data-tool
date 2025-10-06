-- Create the mailchimp_info table for storing Mailchimp API credentials
USE [ZMarketingDB]
GO

-- Create the mailchimp_info table
CREATE TABLE [MKT].[mailchimp_info](
    [id] [int] IDENTITY(1,1) NOT NULL,
    [key_name] [nvarchar](100) NOT NULL,
    [key_value] [nvarchar](500) NOT NULL,
    [description] [nvarchar](255) NULL,
    [created_date] [datetime] NOT NULL DEFAULT GETDATE(),
    [updated_date] [datetime] NOT NULL DEFAULT GETDATE(),
    [is_active] [bit] NOT NULL DEFAULT 1,
    CONSTRAINT [PK_mailchimp_info] PRIMARY KEY CLUSTERED ([id] ASC)
) ON [PRIMARY]
GO

-- Create unique index on key_name to prevent duplicates
CREATE UNIQUE NONCLUSTERED INDEX [IX_mailchimp_info_key_name] ON [MKT].[mailchimp_info] ([key_name] ASC)
GO

-- Insert default API key entry (placeholder - should be updated with actual key)
INSERT INTO [MKT].[mailchimp_info] ([key_name], [key_value], [description]) 
VALUES ('autoemail_api_key', 'your_mailchimp_api_key_here', 'Mailchimp API Key for automated email campaigns')
GO

-- Create table for storing Mailchimp sync runs
CREATE TABLE [MKT].[mailchimp_sync_runs](
    [run_id] [uniqueidentifier] NOT NULL DEFAULT NEWID(),
    [audience_id] [nvarchar](100) NOT NULL,
    [audience_name] [nvarchar](255) NULL,
    [status] [nvarchar](20) NOT NULL DEFAULT 'running',
    [started_at] [datetime] NOT NULL DEFAULT GETDATE(),
    [finished_at] [datetime] NULL,
    [records_processed] [int] NULL,
    [records_success] [int] NULL,
    [records_failed] [int] NULL,
    [dry_run] [bit] NOT NULL DEFAULT 0,
    [include_sms] [bit] NOT NULL DEFAULT 0,
    [error_message] [nvarchar](max) NULL,
    [created_by] [nvarchar](100) NULL,
    CONSTRAINT [PK_mailchimp_sync_runs] PRIMARY KEY CLUSTERED ([run_id] ASC)
) ON [PRIMARY]
GO

-- Create index for better performance on status and date queries
CREATE NONCLUSTERED INDEX [IX_mailchimp_sync_runs_status] ON [MKT].[mailchimp_sync_runs] ([status] ASC, [started_at] DESC)
GO

-- Create table for storing Mailchimp audiences
CREATE TABLE [MKT].[mailchimp_audiences](
    [audience_id] [nvarchar](100) NOT NULL,
    [audience_name] [nvarchar](255) NOT NULL,
    [member_count] [int] NULL,
    [created_date] [datetime] NOT NULL DEFAULT GETDATE(),
    [last_sync_date] [datetime] NULL,
    [is_active] [bit] NOT NULL DEFAULT 1,
    CONSTRAINT [PK_mailchimp_audiences] PRIMARY KEY CLUSTERED ([audience_id] ASC)
) ON [PRIMARY]
GO

-- Insert some default audiences (these would be populated from Mailchimp API)
INSERT INTO [MKT].[mailchimp_audiences] ([audience_id], [audience_name], [member_count]) 
VALUES 
('a1', 'Default Audience', 12450),
('a2', 'Employers (B2B)', 1350),
('a3', 'Members (Retail)', 8850)
GO

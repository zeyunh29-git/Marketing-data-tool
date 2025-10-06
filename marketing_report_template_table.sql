-- Create the marketing_report_template table
CREATE TABLE [MKT].[marketing_report_template](
    [category] [nvarchar](50) NOT NULL,
    [templatename] [nvarchar](255) NOT NULL PRIMARY KEY,
    [sqltext] [nvarchar](max) NULL
) ON [PRIMARY] TEXTIMAGE_ON [PRIMARY]
GO

-- Add some sample data for testing
INSERT INTO [MKT].[marketing_report_template] ([category], [templatename], [sqltext]) VALUES
('Newsletter', 'Monthly Newsletter Report', 'SELECT TOP 100 * FROM MKT.marketing_member_details WHERE deceased = ''N'' AND exited = ''N'''),
('Campaign', 'Campaign Performance Report', 'SELECT campaign_id, COUNT(*) as member_count FROM MKT.marketing_event_version GROUP BY campaign_id'),
('Webinar', 'Webinar Registration Report', 'SELECT event_name, COUNT(*) as registrations FROM MKT.marketing_event WHERE event_category = ''Webinar'' GROUP BY event_name'),
('Regulatory Comms', 'Regulatory Compliance Report', 'SELECT * FROM MKT.marketing_event WHERE event_category = ''Regulatory Comms'''),
('Ad Hoc', 'Custom Member Report', 'SELECT sub_fund, member_number, email, first_name, last_name FROM MKT.marketing_member_details WHERE deceased = ''N'''),
('Excel', 'Excel Export Template', 'SELECT * FROM MKT.marketing_event ORDER BY createddate DESC')
GO

-- Create index for better performance
CREATE INDEX [IX_marketing_report_template_category] ON [MKT].[marketing_report_template] ([category])
GO

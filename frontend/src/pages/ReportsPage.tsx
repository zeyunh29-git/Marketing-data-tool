import { useState, useEffect } from "react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Textarea } from "@/components/ui/textarea";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Checkbox } from "@/components/ui/checkbox";
import { Save, Play, Download, FileText, Database, Upload, FileSpreadsheet, Users, MapPin, Link, AlertCircle, CheckCircle } from "lucide-react";
import { api, type ExcelExportResponse } from "@/lib/api";
import { FileUpload } from "@/components/ui/file-upload";
import { ColumnMapper } from "@/components/ui/column-mapper";
import { AIAgentDialog } from "@/components/ui/ai-agent-dialog";
import { cn } from "@/lib/utils";

interface ReportTemplate {
  category: string;
  templatename: string;
  sqltext: string;
}

interface ReportResult {
  columns: string[];
  data: any[][];
  totalRows: number;
  resultId?: string;
  summary?: ReportSummary;
}

interface ReportSummary {
  totalCount: number;
  duplicateEmails: string[];
  duplicateSMS: string[];
  distinctSalutationsLen2: string[];
  salutationsWithAnd: string[];
  fieldValidation: FieldValidationResult[];
}

interface FieldValidationResult {
  field: string;
  present: boolean;
  validFormat: boolean;
  invalidCount: number;
  sampleInvalid?: string[];
}

interface ProcessedFileResult {
  resultId: string;
  columns: string[];
  data: any[][];
  totalRows: number;
  original_rows: number;
  member_rows: number;
  merged_rows: number;
  column_mapping: Record<string, string>;
  selected_fields: string[];
  merge_column: string;
  common_columns: string[];
}

const REPORT_CATEGORIES = [
  "Newsletter",
  "Campaign", 
  "Webinar",
  "Regulatory Comms",
  "Chandler EDM",
  "Chandler DM",
  "Ad Hoc Email",
  "Ad Hoc Post",
  "Outbound Call",
  "Employer",
  "Excel"
];

// Fields to validate for proper case formatting
const VALIDATION_FIELDS = [
  "Title", "First Name", "Last Name", "Salutation", "Address 1", "Address 2"
];

export default function ReportsPage() {
  const [selectedCategory, setSelectedCategory] = useState<string>("");
  const [templates, setTemplates] = useState<ReportTemplate[]>([]);
  const [selectedTemplate, setSelectedTemplate] = useState<string>("");
  const [sqlText, setSqlText] = useState<string>("");
  const [isLoading, setIsLoading] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [reportResult, setReportResult] = useState<ReportResult | null>(null);
  const [resultId, setResultId] = useState<string>("");
  const [showResults, setShowResults] = useState(false);
  const [exportPath, setExportPath] = useState<string>("");
  const [showExportDialog, setShowExportDialog] = useState(false);
  const [uniqueEmail, setUniqueEmail] = useState(false);
  const [uniqueSMS, setUniqueSMS] = useState(false);
  const [validationErrors, setValidationErrors] = useState<string[]>([]);
  const [sqlValidationStatus, setSqlValidationStatus] = useState<'valid' | 'invalid' | 'pending' | null>(null);

  // Tags and template save states
  const [includeTags, setIncludeTags] = useState(false);
  const [tagsInput, setTagsInput] = useState<string>("");
  const [showSaveTemplateDialog, setShowSaveTemplateDialog] = useState(false);
  const [templateName, setTemplateName] = useState<string>("");
  const [templateComments, setTemplateComments] = useState<string>("");

  // File processing states
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [uploadedFileInfo, setUploadedFileInfo] = useState<any>(null);
  const [processedFileResult, setProcessedFileResult] = useState<ProcessedFileResult | null>(null);
  const [showProcessedResults, setShowProcessedResults] = useState(false);
  const [showEnhancedExportDialog, setShowEnhancedExportDialog] = useState(false);
  const [enhancedExportPath, setEnhancedExportPath] = useState<string>("");
  
  // Column mapping states
  const [columnMapping, setColumnMapping] = useState<Record<string, string>>({});
  const [selectedFields, setSelectedFields] = useState<string[]>([]);
  const [showColumnMapper, setShowColumnMapper] = useState(false);
  const [columnMapperStep, setColumnMapperStep] = useState<"mapping" | "match-fields" | "report-fields">("mapping");
  const [excelSqlFilter, setExcelSqlFilter] = useState<string>("");

  // Load templates when category changes
  useEffect(() => {
    if (selectedCategory) {
      loadTemplates(selectedCategory);
    } else {
      setTemplates([]);
      setSelectedTemplate("");
      setSqlText("");
    }
  }, [selectedCategory]);

  // Load SQL text when template changes
  useEffect(() => {
    if (selectedTemplate && templates.length > 0) {
      const template = templates.find(t => t.templatename === selectedTemplate);
      if (template) {
        setSqlText(template.sqltext);
      }
    }
  }, [selectedTemplate, templates]);

  // Validate SQL when unique options change
  useEffect(() => {
    validateUniqueOptions();
  }, [uniqueEmail, uniqueSMS, sqlText]);

  const validateUniqueOptions = () => {
    const errors: string[] = [];
    
    if (uniqueEmail && !sqlText.toLowerCase().includes('[email]')) {
      errors.push("Email field is required when 'Unique Email' option is selected");
    }
    
    if (uniqueSMS && !sqlText.toLowerCase().includes('[mobile phone]')) {
      errors.push("Mobile Phone field is required when 'Unique SMS' option is selected");
    }
    
    setValidationErrors(errors);
  };

  const loadTemplates = async (category: string) => {
    try {
      setIsLoading(true);
      const response = await api.getReportTemplates(category);
      setTemplates(response);
    } catch (error) {
      console.error("Failed to load templates:", error);
    } finally {
      setIsLoading(false);
    }
  };

  const saveTemplate = () => {
    if (!sqlText.trim()) {
      alert("Please enter SQL text");
      return;
    }
    
    if (!selectedCategory) {
      alert("Please select a category first");
      return;
    }
    
    // Reset form fields
    setTemplateName("");
    setTemplateComments("");
    setShowSaveTemplateDialog(true);
  };

  const handleSaveTemplateConfirm = async () => {
    if (!templateName.trim()) {
      alert("Please enter a template name");
      return;
    }

    try {
      setIsSaving(true);
      await api.createReportTemplate({
        category: selectedCategory,
        templatename: templateName.trim(),
        sqltext: sqlText,
        comments: templateComments.trim()
      });
      alert("Template saved successfully!");
      setShowSaveTemplateDialog(false);
      // Reload templates to show the new one
      if (selectedCategory) {
        await loadTemplates(selectedCategory);
      }
    } catch (error) {
      console.error("Failed to save template:", error);
      alert("Failed to save template");
    } finally {
      setIsSaving(false);
    }
  };

  const runQuery = async () => {
    if (!sqlText.trim()) {
      alert("Please enter SQL text to run");
      return;
    }

    if (validationErrors.length > 0) {
      alert("Please fix validation errors before running the query");
      return;
    }

    if (sqlValidationStatus === 'invalid') {
      alert("Please fix SQL syntax errors before running the query");
      return;
    }

    try {
      setIsLoading(true);
      
      // Add unique constraints to SQL if options are selected
      let finalSql = sqlText;
      if (uniqueEmail || uniqueSMS) {
        finalSql = applyUniqueConstraints(sqlText, uniqueEmail, uniqueSMS);
      }
      
      const result = await api.runReportQuery(finalSql);
      
      // Add tags column if tags are included
      let finalColumns = result.columns;
      let finalData = result.data;
      
      if (includeTags && tagsInput.trim()) {
        const tags = tagsInput.trim();
        finalColumns = [...result.columns, "Tags"];
        finalData = result.data.map(row => [...row, tags]);
      }
      
      // Generate summary report
      const summary = generateSummaryReport(finalColumns, finalData);
      
      setReportResult({
        columns: finalColumns,
        data: finalData,
        totalRows: result.totalRows,
        resultId: result.resultId,
        summary
      });
      setResultId(result.resultId);
      setShowResults(true);
    } catch (error) {
      console.error("Failed to run query:", error);
      alert("Failed to run query. Please check your SQL syntax.");
    } finally {
      setIsLoading(false);
    }
  };

  const validateSQLSyntax = (sql: string): boolean => {
    if (!sql.trim()) return false;
    
    // Basic SQL syntax validation
    const sqlUpper = sql.toUpperCase().trim();
    
    // Check if it starts with SELECT
    if (!sqlUpper.startsWith('SELECT')) {
      return false;
    }
    
    // Check for basic SQL keywords
    const hasFrom = sqlUpper.includes('FROM');
    if (!hasFrom) {
      return false;
    }
    
    // Check for balanced parentheses
    let parenCount = 0;
    for (const char of sql) {
      if (char === '(') parenCount++;
      if (char === ')') parenCount--;
      if (parenCount < 0) return false;
    }
    
    return parenCount === 0;
  };

  const handleSQLChange = (value: string) => {
    setSqlText(value);
    validateUniqueOptions();
    
    // Validate SQL syntax
    if (value.trim()) {
      setSqlValidationStatus('pending');
      setTimeout(() => {
        const isValid = validateSQLSyntax(value);
        setSqlValidationStatus(isValid ? 'valid' : 'invalid');
      }, 500);
    } else {
      setSqlValidationStatus(null);
    }
  };

  const extractColumnsFromSQL = (sql: string): string => {
    // Extract columns from SELECT statement, excluding salutation
    const selectMatch = sql.match(/SELECT\s+(.*?)\s+FROM/i);
    if (!selectMatch) return '*';
    
    const columnList = selectMatch[1];
    if (columnList === '*') return '*';
    
    // Split by comma and filter out salutation columns
    const columns = columnList.split(',').map(col => col.trim());
    const filteredColumns = columns.filter(col => {
      const colLower = col.toLowerCase();
      return !colLower.includes('salutation') && !colLower.includes('as salutation');
    });
    
    return filteredColumns.join(', ');
  };

  const applyUniqueConstraints = (sql: string, uniqueEmail: boolean, uniqueSMS: boolean): string => {
    // Use the template pattern with CTE and ROW_NUMBER() for unique constraints
    const baseColumns = extractColumnsFromSQL(sql);
    if (uniqueEmail && uniqueSMS) {
      return `
        WITH base AS (
          ${sql}
        ),
        sal_by_email AS (
          SELECT Email,
                 STRING_AGG(Sal, ' , ') AS CombinedSalutation
          FROM (SELECT DISTINCT Email, Sal = LTRIM(RTRIM(Salutation))
                FROM base
                WHERE Salutation IS NOT NULL AND LTRIM(RTRIM(Salutation)) <> '') d
          GROUP BY Email
        ),
        picked AS (
          SELECT *,
            ROW_NUMBER() OVER (
              PARTITION BY [Email] 
              ORDER BY [Member_keys] DESC, [Mobile Phone] DESC
            ) AS rn_email,
            ROW_NUMBER() OVER (
              PARTITION BY [Mobile Phone] 
              ORDER BY [Member_keys] DESC
            ) AS rn_sms
          FROM base
        )
        SELECT 
          p.${baseColumns},
          CASE 
            WHEN s.[CombinedSalutation] LIKE '% , %  , % , % , % '
            THEN 'Valued Members'          
            WHEN s.[CombinedSalutation] LIKE '% , %' 
            THEN REVERSE(STUFF(REVERSE(s.[CombinedSalutation]), CHARINDEX(',', REVERSE(s.[CombinedSalutation])), 1, 'dna'))
            ELSE s.[CombinedSalutation] 
          END AS [Salutation],
          rn_sms AS [Mobile_Ranking],
          CASE 
            WHEN p.[Mobile Phone] LIKE '04%' and len(p.[Mobile Phone]) = 12
            THEN REPLACE('+61' + REPLACE(p.[Mobile Phone], ' ', ''), '+6104', '+614')
            ELSE '' 
          END AS [SMS_Mobile]
        FROM picked p
        LEFT JOIN sal_by_email s ON s.Email = p.Email
        WHERE p.rn_email = 1
      `;
    } else if (uniqueEmail) {
      return `
        WITH base AS (
          ${sql}
        ),
        sal_by_email AS (
          SELECT Email,
                 STRING_AGG(Sal, ' , ') AS CombinedSalutation
          FROM (SELECT DISTINCT Email, Sal = LTRIM(RTRIM(Salutation))
                FROM base
                WHERE Salutation IS NOT NULL AND LTRIM(RTRIM(Salutation)) <> '') d
          GROUP BY Email
        ),
        picked AS (
          SELECT *,
            ROW_NUMBER() OVER (
              PARTITION BY [Email] 
              ORDER BY [Member_keys] DESC
            ) AS rn
          FROM base
        )
        SELECT 
          p.${baseColumns},
          CASE 
            WHEN s.[CombinedSalutation] LIKE '% , % , % , % , %'
            THEN 'Valued Members'
            WHEN s.[CombinedSalutation] LIKE '% , %' and s.[CombinedSalutation] not like '% , % , % , % , %'
            THEN REVERSE(STUFF(REVERSE(s.[CombinedSalutation]), CHARINDEX(',', REVERSE(s.[CombinedSalutation])), 1, 'dna'))
            ELSE s.[CombinedSalutation] 
          END AS [Salutation]
        FROM picked p
        LEFT JOIN sal_by_email s ON s.Email = p.Email
        WHERE p.rn = 1
      `;
    } else if (uniqueSMS) {
      return `
        WITH base AS (
          ${sql}
        ),
        picked AS (
          SELECT *,
            ROW_NUMBER() OVER (
              PARTITION BY [Mobile Phone] 
              ORDER BY [Member_keys] DESC
            ) AS rn_sms
          FROM base
        )
        SELECT 
          *,
          CASE 
            WHEN [Mobile Phone] LIKE '04%' AND LEN([Mobile Phone]) = 12 
            THEN REPLACE('+61' + REPLACE([Mobile Phone], ' ', ''), '+6104', '+614')
            ELSE '' 
          END AS [SMS_Mobile]
        FROM picked
        WHERE rn_sms = 1
      `;
    }
    return sql;
  };

  const generateSummaryReport = (columns: string[], data: any[][]): ReportSummary => {
    const summary: ReportSummary = {
      totalCount: data.length,
      duplicateEmails: [],
      duplicateSMS: [],
      distinctSalutationsLen2: [],
      salutationsWithAnd: [],
      fieldValidation: []
    };

    // Check for email and SMS duplicates
    const emailIndex = columns.indexOf('Email');
    const smsIndex = columns.indexOf('Mobile Phone');
    const salutationIndex = columns.indexOf('Salutation');
    
    if (emailIndex !== -1) {
      const emailCounts: Record<string, number> = {};
      data.forEach(row => {
        const email = row[emailIndex];
        if (email) {
          emailCounts[email] = (emailCounts[email] || 0) + 1;
        }
      });
      summary.duplicateEmails = Object.entries(emailCounts)
        .filter(([_, count]) => count > 1)
        .map(([email]) => email);
    }
    
    if (smsIndex !== -1) {
      const smsCounts: Record<string, number> = {};
      data.forEach(row => {
        const sms = row[smsIndex];
        if (sms) {
          smsCounts[sms] = (smsCounts[sms] || 0) + 1;
        }
      });
      summary.duplicateSMS = Object.entries(smsCounts)
        .filter(([_, count]) => count > 1)
        .map(([sms]) => sms);
    }
    
    // Check salutations
    if (salutationIndex !== -1) {
      const salutations = data.map(row => row[salutationIndex]).filter(Boolean);
      const distinctSalutations = [...new Set(salutations)];
      
      // Check for salutations with length 2 (exactly 2 characters)
      summary.distinctSalutationsLen2 = distinctSalutations
        .filter(s => s && typeof s === 'string' && s.length === 2);
      
      // Check for salutations containing 'and'
      summary.salutationsWithAnd = distinctSalutations
        .filter(s => s && typeof s === 'string' && s.toLowerCase().includes(' and '));
    }
    
    // Validate field formats
    summary.fieldValidation = VALIDATION_FIELDS.map(field => {
      const fieldIndex = columns.findIndex(col => 
        col.toLowerCase() === field.toLowerCase().replace(' ', '_')
      );
      
      if (fieldIndex === -1) {
        return {
          field,
          present: false,
          validFormat: false,
          invalidCount: 0
        };
      }
      
      // Check if values follow proper case format
      let invalidCount = 0;
      const sampleInvalid: string[] = [];
      
      data.forEach(row => {
        const value = row[fieldIndex];
        if (value && typeof value === 'string' && !isProperCase(value)) {
          invalidCount++;
          if (sampleInvalid.length < 3) {
            sampleInvalid.push(value);
          }
        }
      });
      
      return {
        field,
        present: true,
        validFormat: invalidCount === 0,
        invalidCount,
        sampleInvalid: sampleInvalid.length > 0 ? sampleInvalid : undefined
      };
    });
    
    return summary;
  };

  const isProperCase = (str: string): boolean => {
    // Check if string follows "Each words starting with first letter upper case, and others lowercase"
    // Treat both spaces and hyphens as word separators
    const words = str.split(/[\s-]+/).filter(word => word.length > 0);
    return words.every(word => {
      if (word.length === 0) return true;
      const firstChar = word[0];
      const rest = word.slice(1);
      return firstChar === firstChar.toUpperCase() && rest === rest.toLowerCase();
    });
  };

  const exportToExcel = async () => {
    if (!reportResult || !resultId) {
      alert("No results to export. Please run a query first.");
      return;
    }

    if (!exportPath.trim()) {
      alert("Please enter a file path");
      return;
    }

    try {
      setIsLoading(true);
      const response: ExcelExportResponse = await api.exportReportToExcel(resultId, exportPath);
      alert(`Report exported successfully!\nFile: ${response.filePath}\nSize: ${response.fileSize} bytes\nRows: ${response.rowsExported}`);
      setShowExportDialog(false);
      setExportPath("");
    } catch (error: any) {
      console.error("Failed to export:", error);
      const errorMessage = error.message || "Failed to export report";
      alert(`Export failed: ${errorMessage}\n\nPlease check:\n1. File path is valid\n2. Directory exists or can be created\n3. You have write permissions\n4. File is not open in Excel`);
    } finally {
      setIsLoading(false);
    }
  };

  // File processing functions
  const handleFileSelect = (file: File) => {
    setSelectedFile(file);
    setUploadedFileInfo(null);
    setProcessedFileResult(null);
    setShowProcessedResults(false);
    setColumnMapping({});
    setSelectedFields([]);
  };

  const handleRemoveFile = () => {
    setSelectedFile(null);
    setUploadedFileInfo(null);
    setProcessedFileResult(null);
    setShowProcessedResults(false);
    setColumnMapping({});
    setSelectedFields([]);
  };

  const uploadFile = async () => {
    if (!selectedFile) {
      alert("Please select a file first");
      return;
    }

    try {
      setIsLoading(true);
      const result = await api.uploadExcelFile(selectedFile);
      setUploadedFileInfo(result);
      // Success alert removed - user will see the success message in the UI instead
    } catch (error: any) {
      console.error("Failed to upload file:", error);
      alert(`Upload failed: ${error.message}`);
    } finally {
      setIsLoading(false);
    }
  };

  const handleMappingComplete = (mapping: Record<string, string>, fields: string[]) => {
    setColumnMapping(mapping);
    setSelectedFields(fields);
    setShowColumnMapper(false);
  };

  const processFile = async () => {
    if (!uploadedFileInfo) {
      alert("Please upload a file first");
      return;
    }

    if (Object.keys(columnMapping).length === 0) {
      alert("Please map at least one column");
      return;
    }

    if (selectedFields.length === 0) {
      alert("Please select at least one field to extract");
      return;
    }

    try {
      setIsLoading(true);
      const result = await api.processExcelFile(uploadedFileInfo.file_path, columnMapping, selectedFields, excelSqlFilter);
      
      setProcessedFileResult({
        resultId: result.resultId,
        columns: result.columns,
        data: result.data,
        totalRows: result.totalRows,
        original_rows: result.original_rows,
        member_rows: result.member_rows,
        merged_rows: result.merged_rows,
        column_mapping: result.column_mapping,
        selected_fields: result.selected_fields,
        merge_column: result.merge_column,
        common_columns: result.common_columns
      });
      setShowProcessedResults(true);
      
      alert(`File processed successfully!\nOriginal: ${result.original_rows} rows\nMember data: ${result.member_rows} rows\nMerged: ${result.merged_rows} rows\nReport fields added: ${result.selected_fields.length}\nMerge column: ${result.merge_column}`);
    } catch (error: any) {
      console.error("Failed to process file:", error);
      alert(`Processing failed: ${error.message}`);
    } finally {
      setIsLoading(false);
    }
  };

  const exportEnhancedExcel = async () => {
    if (!processedFileResult) {
      alert("No processed data to export");
      return;
    }

    try {
      setIsLoading(true);
      const response: ExcelExportResponse = await api.exportEnhancedExcel(processedFileResult.resultId, enhancedExportPath);
      alert(`Enhanced file exported successfully!\nFile: ${response.filePath}\nSize: ${response.fileSize} bytes\nRows: ${response.rowsExported}`);
      setShowEnhancedExportDialog(false);
      setEnhancedExportPath("");
    } catch (error: any) {
      console.error("Failed to export enhanced file:", error);
      const errorMessage = error.message || "Failed to export enhanced file";
      alert(`Export failed: ${errorMessage}`);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="container mx-auto p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Reports</h1>
          <p className="text-muted-foreground">Generate and manage marketing reports</p>
        </div>
        <Badge variant="outline" className="flex items-center gap-2">
          <Database className="h-4 w-4" />
          Report Builder
        </Badge>
      </div>

      <Tabs defaultValue="query" className="w-full">
        <TabsList className="grid w-full grid-cols-2">
          <TabsTrigger value="query">SQL Query Reports</TabsTrigger>
          <TabsTrigger value="excel">Excel File Sync</TabsTrigger>
        </TabsList>

        <TabsContent value="query" className="space-y-6">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Report Configuration */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <FileText className="h-5 w-5" />
                  Report Configuration
                </CardTitle>
                <CardDescription>
                  Select category and template, then customize your SQL query
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                {/* Category Selection */}
                <div className="space-y-2">
                  <Label htmlFor="category">Report Category</Label>
                  <Select value={selectedCategory} onValueChange={setSelectedCategory}>
                    <SelectTrigger>
                      <SelectValue placeholder="Select a category" />
                    </SelectTrigger>
                    <SelectContent>
                      {REPORT_CATEGORIES.map((category) => (
                        <SelectItem key={category} value={category}>
                          {category}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>

                {/* Template Selection */}
                <div className="space-y-2">
                  <Label htmlFor="template">Template</Label>
                  <Select 
                    value={selectedTemplate} 
                    onValueChange={setSelectedTemplate}
                    disabled={!selectedCategory || isLoading}
                  >
                    <SelectTrigger>
                      <SelectValue placeholder="Select a template" />
                    </SelectTrigger>
                    <SelectContent>
                      {templates.map((template) => (
                        <SelectItem key={template.templatename} value={template.templatename}>
                          {template.templatename}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>

                {/* Unique Options */}
                <div className="space-y-2">
                  <Label>Unique Options</Label>
                  <div className="flex gap-4">
                    <div className="flex items-center space-x-2">
                      <Checkbox 
                        id="unique-email" 
                        checked={uniqueEmail}
                        onCheckedChange={(checked) => setUniqueEmail(checked === true)}
                      />
                      <Label htmlFor="unique-email" className="text-sm font-normal">
                        Unique Email
                      </Label>
                    </div>
                    <div className="flex items-center space-x-2">
                      <Checkbox 
                        id="unique-sms" 
                        checked={uniqueSMS}
                        onCheckedChange={(checked) => setUniqueSMS(checked === true)}
                      />
                      <Label htmlFor="unique-sms" className="text-sm font-normal">
                        Unique SMS
                      </Label>
                    </div>
                  </div>
                </div>

                {/* Validation Errors */}
                {validationErrors.length > 0 && (
                  <div className="p-3 bg-red-50 border border-red-200 rounded-lg">
                    <div className="flex items-center gap-2 text-red-800 mb-2">
                      <AlertCircle className="h-4 w-4" />
                      <span className="font-medium">Validation Errors</span>
                    </div>
                    <ul className="text-sm text-red-700 list-disc pl-5 space-y-1">
                      {validationErrors.map((error, index) => (
                        <li key={index}>{error}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {/* SQL Editor */}
                <div className="space-y-2">
                  <div className="flex items-center justify-between">
                    <Label htmlFor="sql">SQL Query</Label>
                    {sqlValidationStatus && (
                      <div className="flex items-center gap-2">
                        {sqlValidationStatus === 'pending' && (
                          <div className="flex items-center gap-1 text-yellow-600">
                            <div className="w-3 h-3 border-2 border-yellow-600 border-t-transparent rounded-full animate-spin"></div>
                            <span className="text-xs">Validating...</span>
                          </div>
                        )}
                        {sqlValidationStatus === 'valid' && (
                          <div className="flex items-center gap-1 text-green-600">
                            <CheckCircle className="w-3 h-3" />
                            <span className="text-xs">Valid SQL</span>
                          </div>
                        )}
                        {sqlValidationStatus === 'invalid' && (
                          <div className="flex items-center gap-1 text-red-600">
                            <AlertCircle className="w-3 h-3" />
                            <span className="text-xs">Invalid SQL</span>
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                  <Textarea
                    id="sql"
                    value={sqlText}
                    onChange={(e) => handleSQLChange(e.target.value)}
                    placeholder="Enter your SQL query here..."
                    className={`min-h-[200px] font-mono text-sm ${
                      sqlValidationStatus === 'invalid' ? 'border-red-300 focus:border-red-500' : 
                      sqlValidationStatus === 'valid' ? 'border-green-300 focus:border-green-500' : ''
                    }`}
                    disabled={!selectedTemplate}
                  />
                  {sqlValidationStatus === 'invalid' && (
                    <div className="text-xs text-red-600">
                      Please check your SQL syntax. Make sure it starts with SELECT and includes a FROM clause.
                    </div>
                  )}
                </div>

                {/* Tags Section */}
                <div className="space-y-3">
                  <div className="flex items-center space-x-2">
                    <Checkbox
                      id="includeTags"
                      checked={includeTags}
                      onCheckedChange={(checked) => {
                        setIncludeTags(checked as boolean);
                        if (!checked) setTagsInput("");
                      }}
                    />
                    <Label htmlFor="includeTags" className="text-sm font-medium">
                      Include Tags in Output
                    </Label>
                  </div>
                  
                  {includeTags && (
                    <div className="space-y-2">
                      <Label htmlFor="tagsInput">Tags (comma-separated)</Label>
                      <Input
                        id="tagsInput"
                        value={tagsInput}
                        onChange={(e) => setTagsInput(e.target.value)}
                        placeholder="Enter tags separated by commas (e.g., marketing, campaign, 2024)"
                        className="w-full"
                      />
                    </div>
                  )}
                </div>

                {/* Action Buttons */}
                <div className="flex gap-2">
                  {/* AI Agent Button - Only show for Ad Hoc category */}
                  {(selectedCategory === "Ad Hoc Email" || selectedCategory === "Ad Hoc Post") && (
                    <AIAgentDialog 
                      onSQLGenerated={(sql) => setSqlText(sql)}
                      category={selectedCategory}
                    />
                  )}
                  
                  <Button 
                    onClick={saveTemplate}
                    disabled={!sqlText.trim() || !selectedCategory || isSaving}
                    className="flex items-center gap-2"
                  >
                    <Save className="h-4 w-4" />
                    {isSaving ? "Saving..." : "Save As New Template"}
                  </Button>
                  <Button 
                    onClick={runQuery}
                    disabled={!sqlText.trim() || isLoading || validationErrors.length > 0 || sqlValidationStatus === 'invalid'}
                    className="flex items-center gap-2"
                  >
                    <Play className="h-4 w-4" />
                    {isLoading ? "Running..." : "Run Query"}
                  </Button>
                  <Button 
                    onClick={() => setShowExportDialog(true)}
                    variant="outline"
                    size="sm"
                    className="flex items-center gap-2"
                  >
                    <Download className="h-4 w-4" />
                    Export to Excel
                  </Button>
                </div>
              </CardContent>
            </Card>

            {/* Results Panel */}
            {showResults && reportResult && (
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center justify-between">
                    <span>Query Results</span>
                    <div className="flex gap-2">
                      <Button
                        onClick={() => setShowExportDialog(true)}
                        className="flex items-center gap-2"
                        size="sm"
                      >
                        <Download className="h-4 w-4" />
                        Export to Excel
                      </Button>
                    </div>
                  </CardTitle>
                  <CardDescription>
                    {reportResult.totalRows} rows returned
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <Tabs defaultValue="data">
                    <TabsList className="mb-4">
                      <TabsTrigger value="data">Data</TabsTrigger>
                      <TabsTrigger value="summary">Summary Report</TabsTrigger>
                    </TabsList>
                    
                    <TabsContent value="data">
                      <div className="border rounded-lg overflow-hidden">
                        <Table>
                          <TableHeader>
                            <TableRow>
                              {reportResult.columns.map((column, index) => (
                                <TableHead key={index} className="font-medium">
                                  {column}
                                </TableHead>
                              ))}
                            </TableRow>
                          </TableHeader>
                          <TableBody>
                            {reportResult.data.slice(0, 10).map((row, rowIndex) => (
                              <TableRow key={rowIndex}>
                                {row.map((cell, cellIndex) => (
                                  <TableCell key={cellIndex} className="text-sm">
                                    {String(cell || "")}
                                  </TableCell>
                                ))}
                              </TableRow>
                            ))}
                          </TableBody>
                        </Table>
                        {reportResult.data.length > 10 && (
                          <div className="p-3 text-center text-sm text-muted-foreground border-t">
                            Showing first 10 rows of {reportResult.totalRows} total rows
                          </div>
                        )}
                      </div>
                    </TabsContent>
                    
                    <TabsContent value="summary">
                      {reportResult.summary && (
                        <div className="space-y-6">
                          <div>
                            <h3 className="text-lg font-medium mb-2">Summary Report</h3>
                            <div className="grid grid-cols-2 gap-4">
                              <div className="p-3 bg-muted rounded-lg">
                                <div className="text-2xl font-bold">{reportResult.summary.totalCount}</div>
                                <div className="text-sm">Total Records</div>
                              </div>
                              <div className="p-3 bg-muted rounded-lg">
                                <div className="text-2xl font-bold">{reportResult.summary.duplicateEmails.length}</div>
                                <div className="text-sm">Duplicate Emails</div>
                              </div>
                              <div className="p-3 bg-muted rounded-lg">
                                <div className="text-2xl font-bold">{reportResult.summary.duplicateSMS.length}</div>
                                <div className="text-sm">Duplicate SMS Numbers</div>
                              </div>
                            </div>
                          </div>
                          
                          {reportResult.summary.duplicateEmails.length > 0 && (
                            <div>
                              <h4 className="font-medium mb-2">Duplicate Emails</h4>
                              <div className="p-3 bg-red-50 border border-red-200 rounded-lg">
                                <ul className="text-sm">
                                  {reportResult.summary.duplicateEmails.map((email, index) => (
                                    <li key={index}>{email}</li>
                                  ))}
                                </ul>
                              </div>
                            </div>
                          )}
                          
                          {reportResult.summary.duplicateSMS.length > 0 && (
                            <div>
                              <h4 className="font-medium mb-2">Duplicate SMS Numbers</h4>
                              <div className="p-3 bg-red-50 border border-red-200 rounded-lg">
                                <ul className="text-sm">
                                  {reportResult.summary.duplicateSMS.map((sms, index) => (
                                    <li key={index}>{sms}</li>
                                  ))}
                                </ul>
                              </div>
                            </div>
                          )}
                          
                          {reportResult.summary.distinctSalutationsLen2.length > 0 && (
                            <div>
                              <h4 className="font-medium mb-2">Salutations with Length 2</h4>
                              <div className="p-3 bg-blue-50 border border-blue-200 rounded-lg">
                                <ul className="text-sm">
                                  {reportResult.summary.distinctSalutationsLen2.map((sal, index) => (
                                    <li key={index}>{sal}</li>
                                  ))}
                                </ul>
                              </div>
                            </div>
                          )}
                          
                          {reportResult.summary.salutationsWithAnd.length > 0 && (
                            <div>
                              <h4 className="font-medium mb-2">Salutations Containing 'and'</h4>
                              <div className="p-3 bg-green-50 border border-green-200 rounded-lg">
                                <ul className="text-sm">
                                  {reportResult.summary.salutationsWithAnd.map((sal, index) => (
                                    <li key={index}>{sal}</li>
                                  ))}
                                </ul>
                              </div>
                            </div>
                          )}
                          
                          <div>
                            <h4 className="font-medium mb-2">Field Validation</h4>
                            <Table>
                              <TableHeader>
                                <TableRow>
                                  <TableHead>Field</TableHead>
                                  <TableHead>Present</TableHead>
                                  <TableHead>Valid Format</TableHead>
                                  <TableHead>Invalid Count</TableHead>
                                  <TableHead>Sample Invalid Values</TableHead>
                                </TableRow>
                              </TableHeader>
                              <TableBody>
                                {reportResult.summary.fieldValidation.map((validation, index) => (
                                  <TableRow key={index}>
                                    <TableCell className="font-medium">{validation.field}</TableCell>
                                    <TableCell>
                                      {validation.present ? (
                                        <Badge variant="outline" className="bg-green-50 text-green-700">
                                          Yes
                                        </Badge>
                                      ) : (
                                        <Badge variant="outline" className="bg-red-50 text-red-700">
                                          No
                                        </Badge>
                                      )}
                                    </TableCell>
                                    <TableCell>
                                      {validation.present ? (
                                        validation.validFormat ? (
                                          <Badge variant="outline" className="bg-green-50 text-green-700">
                                            Valid
                                          </Badge>
                                        ) : (
                                          <Badge variant="outline" className="bg-red-50 text-red-700">
                                            Invalid
                                          </Badge>
                                        )
                                      ) : (
                                        <span>-</span>
                                      )}
                                    </TableCell>
                                    <TableCell>
                                      {validation.present ? validation.invalidCount : "-"}
                                    </TableCell>
                                    <TableCell>
                                      {validation.sampleInvalid && validation.sampleInvalid.length > 0 ? (
                                        <div className="text-xs">
                                          {validation.sampleInvalid.join(", ")}
                                          {validation.invalidCount > 3 && "..."}
                                        </div>
                                      ) : (
                                        <span>-</span>
                                      )}
                                    </TableCell>
                                  </TableRow>
                                ))}
                              </TableBody>
                            </Table>
                          </div>
                        </div>
                      )}
                    </TabsContent>
                  </Tabs>
                </CardContent>
              </Card>
            )}
          </div>
        </TabsContent>

        <TabsContent value="excel" className="space-y-6">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* File Upload and Processing */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <FileSpreadsheet className="h-5 w-5" />
                  Excel File Sync
                </CardTitle>
                <CardDescription>
                  Upload Excel file and sync with member details from database
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                {/* File Upload */}
                <div className="space-y-2">
                  <Label>Upload Excel File</Label>
                  <FileUpload
                    onFileSelect={handleFileSelect}
                    selectedFile={selectedFile}
                    onRemoveFile={handleRemoveFile}
                    onUpload={uploadFile}
                    isUploading={isLoading}
                  />
                </div>

                {/* Upload Info */}
                {uploadedFileInfo && (
                  <div className="p-3 bg-green-50 border border-green-200 rounded-lg">
                    <h4 className="font-medium text-green-800 mb-2">File Uploaded Successfully</h4>
                    <div className="text-sm text-green-700 space-y-1">
                      <p><strong>Filename:</strong> {uploadedFileInfo.filename}</p>
                      <p><strong>Rows:</strong> {uploadedFileInfo.rows}</p>
                      <p><strong>Columns:</strong> {uploadedFileInfo.columns.length}</p>
                      <p><strong>Size:</strong> {(uploadedFileInfo.file_size / 1024 / 1024).toFixed(2)} MB</p>
                    </div>
                    <div className="mt-3 p-2 bg-blue-50 border border-blue-200 rounded text-sm">
                      <p className="text-blue-800 font-medium">Next Steps:</p>
                      <ol className="text-blue-700 mt-1 space-y-1">
                        <li>1. Click "Map Columns" to match Excel headers with database fields</li>
                        <li>2. Select additional fields to extract from the database</li>
                        <li>3. Click "Sync with Database" to process the file</li>
                      </ol>
                    </div>
                  </div>
                )}

                {/* Column Mapping */}
                {uploadedFileInfo && (
                  <div className="space-y-4">
                    {/* Column Mapping Section */}
                    <div className="space-y-2">
                      <div className="flex items-center justify-between">
                        <Label>Step 1: Column Mapping</Label>
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => {
                            setColumnMapperStep("mapping");
                            setShowColumnMapper(true);
                          }}
                          className="flex items-center gap-2"
                        >
                          <MapPin className="h-4 w-4" />
                          {showColumnMapper && columnMapperStep === "mapping" ? "Hide" : "Map Columns"}
                        </Button>
                      </div>
                      {Object.keys(columnMapping).length > 0 && (
                        <div className="p-2 bg-green-50 border border-green-200 rounded text-sm">
                          <strong>✓ Mapped Columns:</strong> {Object.keys(columnMapping).length} of {uploadedFileInfo.columns.length}
                        </div>
                      )}
                    </div>

                    {/* Match Fields Section */}
                    <div className="space-y-2">
                      <div className="flex items-center justify-between">
                        <Label>Step 2: Select Match Fields (Optional)</Label>
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => {
                            setColumnMapperStep("match-fields");
                            setShowColumnMapper(true);
                          }}
                          className="flex items-center gap-2"
                          disabled={Object.keys(columnMapping).length === 0}
                        >
                          <Link className="h-4 w-4" />
                          {showColumnMapper && columnMapperStep === "match-fields" ? "Hide" : "Select Match Fields"}
                        </Button>
                      </div>
                      {Object.keys(columnMapping).length === 0 && (
                        <div className="p-2 bg-yellow-50 border border-yellow-200 rounded text-sm">
                          <strong>⚠ Please map columns first</strong>
                        </div>
                      )}
                    </div>

                    {/* Report Fields Section */}
                    <div className="space-y-2">
                      <div className="flex items-center justify-between">
                        <Label>Step 3: Select Report Fields</Label>
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => {
                            setColumnMapperStep("report-fields");
                            setShowColumnMapper(true);
                          }}
                          className="flex items-center gap-2"
                          disabled={Object.keys(columnMapping).length === 0}
                        >
                          <FileText className="h-4 w-4" />
                          {showColumnMapper && columnMapperStep === "report-fields" ? "Hide" : "Select Report Fields"}
                        </Button>
                      </div>
                      {selectedFields.length > 0 && (
                        <div className="p-2 bg-blue-50 border border-blue-200 rounded text-sm">
                          <strong>✓ Report Fields:</strong> {selectedFields.length} fields selected
                        </div>
                      )}
                    </div>

                    {/* Summary */}
                    {Object.keys(columnMapping).length > 0 && selectedFields.length > 0 && (
                      <div className="p-3 bg-blue-50 border border-blue-200 rounded-lg">
                        <h4 className="font-medium text-blue-800 mb-2">Configuration Summary</h4>
                        <div className="text-sm text-blue-700 space-y-1">
                          <p><strong>Mapped Columns:</strong> {Object.keys(columnMapping).length}</p>
                          <p><strong>Report Fields:</strong> {selectedFields.length} fields</p>
                          <p><strong>Available Fields:</strong> 28 total fields</p>
                          <p><strong>Ready to Process:</strong> ✓ Yes</p>
                        </div>
                      </div>
                    )}
                  </div>
                )}

                {showColumnMapper && uploadedFileInfo && (
                  <ColumnMapper
                    excelColumns={uploadedFileInfo.columns}
                    onMappingComplete={handleMappingComplete}
                    initialStep={columnMapperStep}
                    onClose={() => setShowColumnMapper(false)}
                  />
                )}

                {/* Optional SQL Filter */}
                <div className="space-y-2">
                  <Label htmlFor="sql-filter">Additional SQL Filter (Optional)</Label>
                  <Textarea
                    id="sql-filter"
                    value={excelSqlFilter}
                    onChange={(e) => setExcelSqlFilter(e.target.value)}
                    placeholder="Enter additional SQL WHERE clause (e.g., age > 30 AND state = 'NSW')"
                    className="min-h-[100px] font-mono text-sm"
                  />
                </div>

                {/* Action Buttons */}
                <div className="flex gap-2">
                  {uploadedFileInfo && (
                    <>
                      <Button 
                        onClick={processFile}
                        disabled={Object.keys(columnMapping).length === 0 || selectedFields.length === 0 || isLoading}
                        className="flex items-center gap-2"
                      >
                        <Users className="h-4 w-4" />
                        {isLoading ? "Processing..." : "Sync with Database"}
                      </Button>
                      <Button 
                        onClick={() => setShowEnhancedExportDialog(true)}
                        variant="outline"
                        size="sm"
                        className="flex items-center gap-2"
                        disabled={!processedFileResult}
                      >
                        <Download className="h-4 w-4" />
                        Export Enhanced File
                      </Button>
                    </>
                  )}
                </div>
              </CardContent>
            </Card>

            {/* Processed Results Panel */}
            {showProcessedResults && processedFileResult && (
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center justify-between">
                    <span>Sync Results</span>
                    <Button
                      onClick={() => setShowEnhancedExportDialog(true)}
                      className="flex items-center gap-2"
                      size="sm"
                    >
                      <Download className="h-4 w-4" />
                      Export Enhanced File
                    </Button>
                  </CardTitle>
                  <CardDescription>
                    <div className="grid grid-cols-2 gap-4 text-sm">
                      <div>
                        <span className="font-medium">Original:</span> {processedFileResult.original_rows} rows
                      </div>
                      <div>
                        <span className="font-medium">Database:</span> {processedFileResult.member_rows} rows
                      </div>
                      <div>
                        <span className="font-medium">Merged:</span> {processedFileResult.merged_rows} rows
                      </div>
                      <div>
                        <span className="font-medium">Report Fields:</span> {processedFileResult.selected_fields.length}
                      </div>
                      <div>
                        <span className="font-medium">Merge Column:</span> {processedFileResult.merge_column}
                      </div>
                      <div>
                        <span className="font-medium">Mapped Columns:</span> {Object.keys(processedFileResult.column_mapping).length}
                      </div>
                    </div>
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="border rounded-lg overflow-hidden">
                    <Table>
                      <TableHeader>
                        <TableRow>
                          {processedFileResult.columns.map((column, index) => (
                            <TableHead key={index} className="font-medium">
                              {column}
                            </TableHead>
                          ))}
                        </TableRow>
                      </TableHeader>
                      <TableBody>
                        {processedFileResult.data.slice(0, 10).map((row, rowIndex) => (
                          <TableRow key={rowIndex}>
                            {row.map((cell, cellIndex) => (
                              <TableCell key={cellIndex} className="text-sm">
                                {String(cell || "")}
                              </TableCell>
                            ))}
                          </TableRow>
                        ))}
                      </TableBody>
                    </Table>
                    {processedFileResult.data.length > 10 && (
                      <div className="p-3 text-center text-sm text-muted-foreground border-t">
                        Showing first 10 rows of {processedFileResult.totalRows} total rows
                      </div>
                    )}
                  </div>
                </CardContent>
              </Card>
            )}
          </div>
        </TabsContent>
      </Tabs>

      {/* Export Dialog */}
      <Dialog open={showExportDialog} onOpenChange={setShowExportDialog}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Export to Excel</DialogTitle>
            <DialogDescription>
              Choose where to save your Excel file
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="exportPath">File Path</Label>
              <Input
                id="exportPath"
                value={exportPath}
                onChange={(e) => setExportPath(e.target.value)}
                placeholder="C:\Reports\my_report.xlsx"
              />
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setShowExportDialog(false)}>
              Cancel
            </Button>
            <Button onClick={exportToExcel} disabled={!exportPath.trim() || isLoading}>
              {isLoading ? "Exporting..." : "Export"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* Enhanced Export Dialog */}
      <Dialog open={showEnhancedExportDialog} onOpenChange={setShowEnhancedExportDialog}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Export Enhanced Excel File</DialogTitle>
            <DialogDescription>
              Choose where to save your enhanced Excel file
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="enhancedExportPath">File Path (Optional)</Label>
              <Input
                id="enhancedExportPath"
                value={enhancedExportPath}
                onChange={(e) => setEnhancedExportPath(e.target.value)}
                placeholder="Leave empty for auto-generated filename"
              />
              <p className="text-xs text-muted-foreground">
                If left empty, a filename will be generated automatically based on your original file
              </p>
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setShowEnhancedExportDialog(false)}>
              Cancel
            </Button>
            <Button onClick={exportEnhancedExcel} disabled={isLoading}>
              {isLoading ? "Exporting..." : "Export Enhanced File"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* Save Template Dialog */}
      <Dialog open={showSaveTemplateDialog} onOpenChange={setShowSaveTemplateDialog}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Save New Template</DialogTitle>
            <DialogDescription>
              {selectedTemplate ? 
                `Creating new template based on "${selectedTemplate}" in category "${selectedCategory}"` :
                `Creating new template in category "${selectedCategory}"`
              }
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="templateName">Template Name *</Label>
              <Input
                id="templateName"
                value={templateName}
                onChange={(e) => setTemplateName(e.target.value)}
                placeholder="Enter template name"
                required
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="templateComments">Comments</Label>
              <Textarea
                id="templateComments"
                value={templateComments}
                onChange={(e) => setTemplateComments(e.target.value)}
                placeholder="Enter comments about this template (optional)"
                rows={3}
              />
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setShowSaveTemplateDialog(false)}>
              Cancel
            </Button>
            <Button onClick={handleSaveTemplateConfirm} disabled={!templateName.trim() || isSaving}>
              {isSaving ? "Saving..." : "Save Template"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
}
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
import { Save, Play, Download, FileText, Database, Upload, FileSpreadsheet, Users, MapPin, Link } from "lucide-react";
import { api, type ExcelExportResponse } from "@/lib/api";
import { FileUpload } from "@/components/ui/file-upload";
import { ColumnMapper } from "@/components/ui/column-mapper";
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

  const saveTemplate = async () => {
    if (!selectedTemplate || !sqlText.trim()) {
      alert("Please select a template and enter SQL text");
      return;
    }

    try {
      setIsSaving(true);
      await api.updateReportTemplate(selectedTemplate, sqlText);
      alert("Template saved successfully!");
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

    try {
      setIsLoading(true);
      const result = await api.runReportQuery(sqlText);
      
      setReportResult({
        columns: result.columns,
        data: result.data,
        totalRows: result.totalRows,
        resultId: result.resultId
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
      const result = await api.processExcelFile(uploadedFileInfo.file_path, columnMapping, selectedFields, sqlText);
      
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

                {/* SQL Editor */}
                <div className="space-y-2">
                  <Label htmlFor="sql">SQL Query</Label>
                  <Textarea
                    id="sql"
                    value={sqlText}
                    onChange={(e) => setSqlText(e.target.value)}
                    placeholder="Enter your SQL query here..."
                    className="min-h-[200px] font-mono text-sm"
                    disabled={!selectedTemplate}
                  />
                </div>

                {/* Action Buttons */}
                <div className="flex gap-2">
                  <Button 
                    onClick={saveTemplate}
                    disabled={!selectedTemplate || !sqlText.trim() || isSaving}
                    className="flex items-center gap-2"
                  >
                    <Save className="h-4 w-4" />
                    {isSaving ? "Saving..." : "Save Template"}
                  </Button>
                  <Button 
                    onClick={runQuery}
                    disabled={!sqlText.trim() || isLoading}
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
                    <Button
                      onClick={() => setShowExportDialog(true)}
                      className="flex items-center gap-2"
                      size="sm"
                    >
                      <Download className="h-4 w-4" />
                      Export to Excel
                    </Button>
                  </CardTitle>
                  <CardDescription>
                    {reportResult.totalRows} rows returned
                  </CardDescription>
                </CardHeader>
                <CardContent>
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
                    value={sqlText}
                    onChange={(e) => setSqlText(e.target.value)}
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
    </div>
  );
}

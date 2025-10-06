import React, { useState, useEffect } from "react";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Checkbox } from "@/components/ui/checkbox";
import { Database, FileSpreadsheet, ArrowRight, CheckSquare, MapPin, Link, FileText, X } from "lucide-react";
import { api } from "@/lib/api";

interface ColumnMapperProps {
  excelColumns: string[];
  onMappingComplete: (columnMapping: Record<string, string>, selectedFields: string[]) => void;
  initialStep?: "mapping" | "match-fields" | "report-fields";
  onClose?: () => void;
}

export function ColumnMapper({ excelColumns, onMappingComplete, initialStep = "mapping", onClose }: ColumnMapperProps) {
  const [availableFields, setAvailableFields] = useState<string[]>([]);
  const [fieldDescriptions, setFieldDescriptions] = useState<Record<string, string>>({});
  const [columnMapping, setColumnMapping] = useState<Record<string, string>>({});
  const [selectedFields, setSelectedFields] = useState<string[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [step, setStep] = useState<"mapping" | "match-fields" | "report-fields">(initialStep);

  // Load available fields from database
  useEffect(() => {
    loadAvailableFields();
  }, []);

  const loadAvailableFields = async () => {
    try {
      setIsLoading(true);
      const response = await api.getAvailableFields();
      setAvailableFields(response.available_fields || []);
      setFieldDescriptions(response.field_descriptions || {});
    } catch (error) {
      console.error("Failed to load available fields:", error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleColumnMap = (excelColumn: string, dbColumn: string) => {
    setColumnMapping(prev => ({
      ...prev,
      [excelColumn]: dbColumn
    }));
  };

  const handleFieldToggle = (field: string, checked: boolean) => {
    if (checked) {
      setSelectedFields([...selectedFields, field]);
    } else {
      setSelectedFields(selectedFields.filter(f => f !== field));
    }
  };

  const handleSelectAll = () => {
    setSelectedFields([...availableFields]);
  };

  const handleClearAll = () => {
    setSelectedFields([]);
  };

  const handleNext = () => {
    if (Object.keys(columnMapping).length === 0) {
      alert("Please map at least one column");
      return;
    }
    setStep("match-fields");
  };

  const handleBack = () => {
    if (step === "match-fields") {
      setStep("mapping");
    } else if (step === "report-fields") {
      setStep("match-fields");
    }
  };

  const handleNextToReportFields = () => {
    setStep("report-fields");
  };

  const handleApply = () => {
    if (selectedFields.length === 0) {
      alert("Please select at least one field to extract");
      return;
    }
    onMappingComplete(columnMapping, selectedFields);
  };

  const getFieldDescription = (field: string) => {
    return fieldDescriptions[field] || "No description available";
  };

  const commonFields = [
    "Member Number", "Account Number", "Sub Fund", 
    "Email", "First Name", "Last Name", "DPID"
  ];

  if (isLoading) {
    return (
      <div className="p-4 text-center text-muted-foreground">
        Loading database fields...
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle className="flex items-center gap-2">
              <MapPin className="h-5 w-5" />
              Column Mapping & Field Selection
            </CardTitle>
            {onClose && (
              <Button
                variant="ghost"
                size="sm"
                onClick={onClose}
                className="h-8 w-8 p-0"
              >
                <X className="h-4 w-4" />
              </Button>
            )}
          </div>
          <CardDescription>
            Map Excel columns to database fields and select fields to extract
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          {/* Step Indicator */}
          <div className="flex items-center justify-center space-x-4 mb-6">
            <div className={`flex items-center space-x-2 ${step === "mapping" ? "text-primary" : "text-muted-foreground"}`}>
              <div className={`w-8 h-8 rounded-full flex items-center justify-center ${step === "mapping" ? "bg-primary text-primary-foreground" : "bg-muted"}`}>
                1
              </div>
              <span>Map Columns</span>
            </div>
            <ArrowRight className="h-4 w-4 text-muted-foreground" />
            <div className={`flex items-center space-x-2 ${step === "match-fields" ? "text-primary" : "text-muted-foreground"}`}>
              <div className={`w-8 h-8 rounded-full flex items-center justify-center ${step === "match-fields" ? "bg-primary text-primary-foreground" : "bg-muted"}`}>
                2
              </div>
              <span>Match Fields</span>
            </div>
            <ArrowRight className="h-4 w-4 text-muted-foreground" />
            <div className={`flex items-center space-x-2 ${step === "report-fields" ? "text-primary" : "text-muted-foreground"}`}>
              <div className={`w-8 h-8 rounded-full flex items-center justify-center ${step === "report-fields" ? "bg-primary text-primary-foreground" : "bg-muted"}`}>
                3
              </div>
              <span>Report Fields</span>
            </div>
          </div>

          {step === "mapping" && (
            <div className="space-y-4">
              <div className="space-y-2">
                <Label className="flex items-center gap-2">
                  <FileSpreadsheet className="h-4 w-4" />
                  Map Excel Columns to Database Fields
                </Label>
                <p className="text-sm text-muted-foreground">
                  Select which database field each Excel column should map to for matching records
                </p>
              </div>

              <div className="space-y-3">
                {excelColumns.map((excelColumn) => (
                  <div key={excelColumn} className="flex items-center space-x-3 p-3 border rounded-lg">
                    <div className="flex-1">
                      <Label className="font-medium">{excelColumn}</Label>
                      <p className="text-xs text-muted-foreground">Excel Column</p>
                    </div>
                    <ArrowRight className="h-4 w-4 text-muted-foreground" />
                    <div className="flex-1">
                      <Select 
                        value={columnMapping[excelColumn] || ""} 
                        onValueChange={(value) => handleColumnMap(excelColumn, value)}
                      >
                        <SelectTrigger>
                          <SelectValue placeholder="Select database field" />
                        </SelectTrigger>
                        <SelectContent>
                          {availableFields.map((dbField) => (
                            <SelectItem key={dbField} value={dbField}>
                              <div className="flex items-center gap-2">
                                {dbField}
                                {commonFields.includes(dbField) && (
                                  <Badge variant="outline" className="text-xs">Common</Badge>
                                )}
                              </div>
                            </SelectItem>
                          ))}
                        </SelectContent>
                      </Select>
                      {columnMapping[excelColumn] && (
                        <p className="text-xs text-muted-foreground mt-1">
                          {getFieldDescription(columnMapping[excelColumn])}
                        </p>
                      )}
                    </div>
                  </div>
                ))}
              </div>

              <div className="flex justify-between items-center pt-4">
                <div className="text-sm text-muted-foreground">
                  {Object.keys(columnMapping).length} of {excelColumns.length} columns mapped
                </div>
                <Button onClick={handleNext} disabled={Object.keys(columnMapping).length === 0}>
                  Next: Select Match Fields
                </Button>
              </div>
            </div>
          )}

          {step === "match-fields" && (
            <div className="space-y-4">
              <div className="space-y-2">
                <Label className="flex items-center gap-2">
                  <Link className="h-4 w-4" />
                  Select Match Fields (Optional)
                </Label>
                <p className="text-sm text-muted-foreground">
                  These fields will be used to match records between your Excel file and the database. 
                  If you don't select any, the first mapped column will be used.
                </p>
              </div>

              <div className="flex items-center justify-between">
                <span className="text-sm font-medium">Match Fields ({selectedFields.length} selected)</span>
                <div className="flex gap-2">
                  <Button variant="outline" size="sm" onClick={handleSelectAll}>
                    Select All
                  </Button>
                  <Button variant="outline" size="sm" onClick={handleClearAll}>
                    Clear All
                  </Button>
                </div>
              </div>
              
              <div className="grid grid-cols-2 md:grid-cols-3 gap-2 max-h-60 overflow-y-auto border rounded-lg p-3">
                {availableFields.map((field) => (
                  <div key={field} className="flex items-center space-x-2">
                    <Checkbox
                      id={field}
                      checked={selectedFields.includes(field)}
                      onCheckedChange={(checked) => handleFieldToggle(field, checked as boolean)}
                    />
                    <Label htmlFor={field} className="text-sm cursor-pointer">
                      <div className="flex items-center gap-1">
                        {field}
                        {commonFields.includes(field) && (
                          <Badge variant="outline" className="text-xs">Common</Badge>
                        )}
                      </div>
                      <div className="text-xs text-muted-foreground">
                        {getFieldDescription(field)}
                      </div>
                    </Label>
                  </div>
                ))}
              </div>

              <div className="flex justify-between items-center pt-4">
                <Button variant="outline" onClick={handleBack}>
                  Back to Mapping
                </Button>
                <Button onClick={handleNextToReportFields}>
                  Next: Select Report Fields
                </Button>
              </div>
            </div>
          )}

          {step === "report-fields" && (
            <div className="space-y-4">
              <div className="space-y-2">
                <Label className="flex items-center gap-2">
                  <FileText className="h-4 w-4" />
                  Select Report Fields
                </Label>
                <p className="text-sm text-muted-foreground">
                  Choose which additional fields from the database you want to add to your Excel file
                </p>
              </div>

              <div className="flex items-center justify-between">
                <span className="text-sm font-medium">Report Fields ({selectedFields.length} selected)</span>
                <div className="flex gap-2">
                  <Button variant="outline" size="sm" onClick={handleSelectAll}>
                    Select All
                  </Button>
                  <Button variant="outline" size="sm" onClick={handleClearAll}>
                    Clear All
                  </Button>
                </div>
              </div>
              
              <div className="grid grid-cols-2 md:grid-cols-3 gap-2 max-h-60 overflow-y-auto border rounded-lg p-3">
                {availableFields.map((field) => (
                  <div key={field} className="flex items-center space-x-2">
                    <Checkbox
                      id={field}
                      checked={selectedFields.includes(field)}
                      onCheckedChange={(checked) => handleFieldToggle(field, checked as boolean)}
                    />
                    <Label htmlFor={field} className="text-sm cursor-pointer">
                      <div className="flex items-center gap-1">
                        {field}
                        {commonFields.includes(field) && (
                          <Badge variant="outline" className="text-xs">Common</Badge>
                        )}
                      </div>
                      <div className="text-xs text-muted-foreground">
                        {getFieldDescription(field)}
                      </div>
                    </Label>
                  </div>
                ))}
              </div>

              <div className="flex justify-between items-center pt-4">
                <Button variant="outline" onClick={handleBack}>
                  Back to Match Fields
                </Button>
                <Button onClick={handleApply} disabled={selectedFields.length === 0}>
                  Apply Mapping & Selection
                </Button>
              </div>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}

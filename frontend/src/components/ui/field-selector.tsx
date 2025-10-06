import React, { useState, useEffect } from "react";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Checkbox } from "@/components/ui/checkbox";
import { Database, Filter, CheckSquare } from "lucide-react";
import { api } from "@/lib/api";

interface FieldSelectorProps {
  uploadedColumns: string[];
  onFieldsSelected: (filterField: string, selectedFields: string[]) => void;
}

export function FieldSelector({ uploadedColumns, onFieldsSelected }: FieldSelectorProps) {
  const [availableFields, setAvailableFields] = useState<string[]>([]);
  const [filterField, setFilterField] = useState<string>("");
  const [selectedFields, setSelectedFields] = useState<string[]>([]);
  const [isLoading, setIsLoading] = useState(false);

  // Load available fields from database
  useEffect(() => {
    loadAvailableFields();
  }, []);

  const loadAvailableFields = async () => {
    try {
      setIsLoading(true);
      const response = await api.getAvailableFields();
      setAvailableFields(response.available_fields || []);
    } catch (error) {
      console.error("Failed to load available fields:", error);
    } finally {
      setIsLoading(false);
    }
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

  const handleApply = () => {
    if (!filterField) {
      alert("Please select a filter field");
      return;
    }
    if (selectedFields.length === 0) {
      alert("Please select at least one field to extract");
      return;
    }
    onFieldsSelected(filterField, selectedFields);
  };

  const commonFilterFields = [
    "member_number", "account_number", "sub_fund", 
    "email", "first_name", "last_name"
  ];

  return (
    <div className="space-y-4">
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Database className="h-5 w-5" />
            Field Selection
          </CardTitle>
          <CardDescription>
            Choose filter field and database fields to extract
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          {/* Filter Field Selection */}
          <div className="space-y-2">
            <Label className="flex items-center gap-2">
              <Filter className="h-4 w-4" />
              Filter Field (from uploaded file)
            </Label>
            <Select value={filterField} onValueChange={setFilterField}>
              <SelectTrigger>
                <SelectValue placeholder="Select field to match with database" />
              </SelectTrigger>
              <SelectContent>
                {uploadedColumns.map((column) => (
                  <SelectItem key={column} value={column}>
                    <div className="flex items-center gap-2">
                      {column}
                      {commonFilterFields.includes(column.toLowerCase()) && (
                        <Badge variant="outline" className="text-xs">Common</Badge>
                      )}
                    </div>
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
            <p className="text-xs text-muted-foreground">
              This field will be used to match records between your Excel file and the database
            </p>
          </div>

          {/* Database Fields Selection */}
          <div className="space-y-2">
            <div className="flex items-center justify-between">
              <Label className="flex items-center gap-2">
                <CheckSquare className="h-4 w-4" />
                Database Fields to Extract ({selectedFields.length} selected)
              </Label>
              <div className="flex gap-2">
                <Button variant="outline" size="sm" onClick={handleSelectAll}>
                  Select All
                </Button>
                <Button variant="outline" size="sm" onClick={handleClearAll}>
                  Clear All
                </Button>
              </div>
            </div>
            
            {isLoading ? (
              <div className="p-4 text-center text-muted-foreground">
                Loading available fields...
              </div>
            ) : (
              <div className="grid grid-cols-2 md:grid-cols-3 gap-2 max-h-60 overflow-y-auto border rounded-lg p-3">
                {availableFields.map((field) => (
                  <div key={field} className="flex items-center space-x-2">
                    <Checkbox
                      id={field}
                      checked={selectedFields.includes(field)}
                      onCheckedChange={(checked) => handleFieldToggle(field, checked as boolean)}
                    />
                    <Label htmlFor={field} className="text-sm cursor-pointer">
                      {field}
                    </Label>
                  </div>
                ))}
              </div>
            )}
            
            <p className="text-xs text-muted-foreground">
              These fields will be extracted from the database and added to your Excel file
            </p>
          </div>

          {/* Action Button */}
          <Button 
            onClick={handleApply}
            disabled={!filterField || selectedFields.length === 0}
            className="w-full"
          >
            Apply Field Selection
          </Button>
        </CardContent>
      </Card>
    </div>
  );
}

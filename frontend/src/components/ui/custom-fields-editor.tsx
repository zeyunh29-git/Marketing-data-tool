import React, { useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Textarea } from "@/components/ui/textarea";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Plus, Trash2, Calculator, Database } from "lucide-react";

export interface CustomField {
  name: string;
  type: string;
  description: string;
  config: Record<string, any>;
}

interface CustomFieldsEditorProps {
  fields: CustomField[];
  onFieldsChange: (fields: CustomField[]) => void;
}

const FIELD_TYPES = [
  {
    value: "age_band",
    label: "Age Band",
    description: "Categorize members by age groups"
  },
  {
    value: "balance_category",
    label: "Balance Category", 
    description: "Categorize members by balance ranges"
  },
  {
    value: "tenure_category",
    label: "Tenure Category",
    description: "Categorize members by years of membership"
  },
  {
    value: "engagement_score",
    label: "Engagement Score",
    description: "Calculate engagement level based on multiple factors"
  },
  {
    value: "risk_profile",
    label: "Risk Profile",
    description: "Calculate risk profile based on age, balance, tenure"
  },
  {
    value: "custom_formula",
    label: "Custom Formula",
    description: "Create custom calculation using available fields"
  }
];

export function CustomFieldsEditor({ fields, onFieldsChange }: CustomFieldsEditorProps) {
  const [newField, setNewField] = useState<Partial<CustomField>>({
    name: "",
    type: "",
    description: "",
    config: {}
  });

  const addField = () => {
    if (!newField.name || !newField.type) {
      alert("Please provide field name and type");
      return;
    }

    // Check for duplicate names
    if (fields.some(f => f.name === newField.name)) {
      alert("Field name already exists");
      return;
    }

    const field: CustomField = {
      name: newField.name,
      type: newField.type,
      description: newField.description || "",
      config: newField.config || {}
    };

    onFieldsChange([...fields, field]);
    setNewField({ name: "", type: "", description: "", config: {} });
  };

  const removeField = (index: number) => {
    const updatedFields = fields.filter((_, i) => i !== index);
    onFieldsChange(updatedFields);
  };

  const updateField = (index: number, field: CustomField) => {
    const updatedFields = [...fields];
    updatedFields[index] = field;
    onFieldsChange(updatedFields);
  };

  const getFieldTypeDescription = (type: string) => {
    return FIELD_TYPES.find(t => t.value === type)?.description || "";
  };

  return (
    <div className="space-y-4">
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Calculator className="h-5 w-5" />
            Custom Calculated Fields
          </CardTitle>
          <CardDescription>
            Add calculated fields to enhance your data with insights
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          {/* Add New Field */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 p-4 border rounded-lg">
            <div className="space-y-2">
              <Label htmlFor="field-name">Field Name</Label>
              <Input
                id="field-name"
                value={newField.name}
                onChange={(e) => setNewField({ ...newField, name: e.target.value })}
                placeholder="e.g., age_band, engagement_score"
              />
            </div>
            
            <div className="space-y-2">
              <Label htmlFor="field-type">Field Type</Label>
              <Select value={newField.type} onValueChange={(value) => setNewField({ ...newField, type: value })}>
                <SelectTrigger>
                  <SelectValue placeholder="Select field type" />
                </SelectTrigger>
                <SelectContent>
                  {FIELD_TYPES.map((type) => (
                    <SelectItem key={type.value} value={type.value}>
                      <div>
                        <div className="font-medium">{type.label}</div>
                        <div className="text-xs text-muted-foreground">{type.description}</div>
                      </div>
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            {newField.type === "custom_formula" && (
              <div className="md:col-span-2 space-y-2">
                <Label htmlFor="field-formula">Custom Formula</Label>
                <Textarea
                  id="field-formula"
                  value={newField.config?.formula || ""}
                  onChange={(e) => setNewField({ 
                    ...newField, 
                    config: { ...newField.config, formula: e.target.value }
                  })}
                  placeholder="e.g., age * balance / 1000, or (age > 30) & (balance > 50000)"
                  className="font-mono text-sm"
                />
                <p className="text-xs text-muted-foreground">
                  Use available columns: age, balance, tenure_years, gender, state, etc.
                </p>
              </div>
            )}

            <div className="md:col-span-2 space-y-2">
              <Label htmlFor="field-description">Description (Optional)</Label>
              <Input
                id="field-description"
                value={newField.description}
                onChange={(e) => setNewField({ ...newField, description: e.target.value })}
                placeholder="Brief description of this calculated field"
              />
            </div>

            <div className="md:col-span-2">
              <Button onClick={addField} className="flex items-center gap-2">
                <Plus className="h-4 w-4" />
                Add Field
              </Button>
            </div>
          </div>

          {/* Existing Fields */}
          {fields.length > 0 && (
            <div className="space-y-2">
              <Label>Added Fields ({fields.length})</Label>
              <div className="space-y-2">
                {fields.map((field, index) => (
                  <div key={index} className="flex items-center justify-between p-3 border rounded-lg">
                    <div className="flex items-center gap-3">
                      <Database className="h-4 w-4 text-blue-600" />
                      <div>
                        <div className="font-medium">{field.name}</div>
                        <div className="text-sm text-muted-foreground">
                          {getFieldTypeDescription(field.type)}
                        </div>
                        {field.description && (
                          <div className="text-xs text-muted-foreground mt-1">
                            {field.description}
                          </div>
                        )}
                      </div>
                    </div>
                    <div className="flex items-center gap-2">
                      <Badge variant="outline">{field.type}</Badge>
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={() => removeField(index)}
                        className="text-red-600 hover:text-red-700"
                      >
                        <Trash2 className="h-4 w-4" />
                      </Button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}

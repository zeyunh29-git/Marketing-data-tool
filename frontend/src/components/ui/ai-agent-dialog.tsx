import { useState } from "react";
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Loader2, Bot, Code, CheckCircle, AlertCircle } from "lucide-react";
import { api } from "@/lib/api";

interface AIAgentDialogProps {
  onSQLGenerated: (sql: string) => void;
  category: string;
}

export function AIAgentDialog({ onSQLGenerated, category }: AIAgentDialogProps) {
  const [isOpen, setIsOpen] = useState(false);
  const [userInput, setUserInput] = useState("");
  const [isGenerating, setIsGenerating] = useState(false);
  const [generatedSQL, setGeneratedSQL] = useState("");
  const [error, setError] = useState("");
  const [schemaContext, setSchemaContext] = useState<any>(null);

  const handleGenerateSQL = async () => {
    if (!userInput.trim()) {
      setError("Please enter a description of what you want to query");
      return;
    }

    try {
      setIsGenerating(true);
      setError("");
      
      const response = await api.generateSQLWithAI(userInput, category);
      setGeneratedSQL(response.generated_sql);
      setSchemaContext(response.schema_context);
    } catch (err) {
      console.error("Failed to generate SQL:", err);
      setError("Failed to generate SQL. Please try again.");
    } finally {
      setIsGenerating(false);
    }
  };

  const handleUseSQL = () => {
    onSQLGenerated(generatedSQL);
    setIsOpen(false);
    setUserInput("");
    setGeneratedSQL("");
    setError("");
  };

  const handleClose = () => {
    setIsOpen(false);
    setUserInput("");
    setGeneratedSQL("");
    setError("");
  };

  return (
    <Dialog open={isOpen} onOpenChange={setIsOpen}>
      <DialogTrigger asChild>
        <Button variant="outline" className="flex items-center gap-2">
          <Bot className="h-4 w-4" />
          Use AI
        </Button>
      </DialogTrigger>
      <DialogContent className="max-w-4xl max-h-[80vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2">
            <Bot className="h-5 w-5" />
            AI SQL Query Generator
          </DialogTitle>
          <DialogDescription>
            Describe what data you want to retrieve and I'll generate a SQL query for you.
          </DialogDescription>
        </DialogHeader>

        <div className="space-y-6">
          {/* User Input Section */}
          <div className="space-y-2">
            <Label htmlFor="user-input">What data do you want to retrieve?</Label>
            <Textarea
              id="user-input"
              value={userInput}
              onChange={(e) => setUserInput(e.target.value)}
              placeholder="e.g., Show me all members with email addresses, or Count members by age group, or List members from New South Wales..."
              className="min-h-[100px]"
              disabled={isGenerating}
            />
            <div className="flex justify-end">
              <Button 
                onClick={handleGenerateSQL} 
                disabled={isGenerating || !userInput.trim()}
                className="flex items-center gap-2"
              >
                {isGenerating ? (
                  <>
                    <Loader2 className="h-4 w-4 animate-spin" />
                    Generating...
                  </>
                ) : (
                  <>
                    <Bot className="h-4 w-4" />
                    Generate SQL
                  </>
                )}
              </Button>
            </div>
          </div>

          {/* Error Display */}
          {error && (
            <div className="flex items-center gap-2 p-3 bg-red-50 border border-red-200 rounded-md">
              <AlertCircle className="h-4 w-4 text-red-600" />
              <span className="text-red-700">{error}</span>
            </div>
          )}

          {/* Generated SQL Section */}
          {generatedSQL && (
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Code className="h-5 w-5" />
                  Generated SQL Query
                </CardTitle>
                <CardDescription>
                  Review the generated query and click "Use This Query" to apply it to your report.
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div className="bg-gray-50 p-4 rounded-md">
                    <pre className="text-sm font-mono whitespace-pre-wrap overflow-x-auto">
                      {generatedSQL}
                    </pre>
                  </div>
                  
                  {/* Schema Context */}
                  {schemaContext && (
                    <div className="space-y-2">
                      <Label className="text-sm font-medium">Available Fields:</Label>
                      <div className="flex flex-wrap gap-1">
                        {schemaContext.columns?.slice(0, 10).map((col: any, index: number) => (
                          <Badge key={index} variant="secondary" className="text-xs">
                            {col.name}
                          </Badge>
                        ))}
                        {schemaContext.columns?.length > 10 && (
                          <Badge variant="outline" className="text-xs">
                            +{schemaContext.columns.length - 10} more
                          </Badge>
                        )}
                      </div>
                    </div>
                  )}
                </div>
              </CardContent>
            </Card>
          )}
        </div>

        <DialogFooter className="flex gap-2">
          <Button variant="outline" onClick={handleClose}>
            Cancel
          </Button>
          {generatedSQL && (
            <Button onClick={handleUseSQL} className="flex items-center gap-2">
              <CheckCircle className="h-4 w-4" />
              Use This Query
            </Button>
          )}
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}

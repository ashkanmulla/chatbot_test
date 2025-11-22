import { Database, Table, CheckCircle } from "lucide-react";

interface ThinkingIndicatorProps {
  reasoningSteps?: string[];
}

export default function ThinkingIndicator({ reasoningSteps = [] }: ThinkingIndicatorProps) {
  // Determine the status text to display
  const getStatusText = () => {
    if (reasoningSteps.length === 0) {
      return "Thinking...";
    }
    
    const latestStep = reasoningSteps[reasoningSteps.length - 1];
    
    if (latestStep.toLowerCase().includes("sql") || latestStep.toLowerCase().includes("database")) {
      return "Executing database query...";
    } else if (latestStep.toLowerCase().includes("search")) {
      return "Searching the web...";
    } else if (latestStep.toLowerCase().includes("analyz")) {
      return "Analyzing data...";
    } else if (latestStep.toLowerCase().includes("generating")) {
      return "Generating response...";
    } else if (latestStep.toLowerCase().includes("reason")) {
      return "Reasoning...";
    } else if (latestStep.toLowerCase().includes("process")) {
      return "Processing...";
    } else {
      return latestStep || "Thinking...";
    }
  };

  // Get icon based on step type
  const getStepIcon = (step: string) => {
    const stepLower = step.toLowerCase();
    if (stepLower.includes("sql") || stepLower.includes("query") || stepLower.includes("database")) {
      return <Database className="w-3 h-3 text-primary" />;
    } else if (stepLower.includes("table") || stepLower.includes("row")) {
      return <Table className="w-3 h-3 text-green-600" />;
    } else if (stepLower.includes("✅") || stepLower.includes("returned")) {
      return <CheckCircle className="w-3 h-3 text-green-600" />;
    }
    return <span className="text-primary">•</span>;
  };

  // Check if step contains SQL code
  const containsSQLCode = (step: string) => {
    return step.includes("SELECT") || step.includes("FROM") || step.includes("WHERE");
  };

  // Format SQL query for display
  const formatSQL = (step: string) => {
    // Extract SQL query from step if present
    const sqlMatch = step.match(/Query:\s*(.+?)(?:$|\n)/i);
    if (sqlMatch) {
      return sqlMatch[1];
    }
    return step;
  };

  return (
    <div className="group w-full" data-testid="thinking-indicator">
      <div className="max-w-3xl mx-auto px-4 py-6">
        <div className="flex gap-6">
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2 mb-2">
              <span className="text-sm font-semibold text-foreground">CEO Chatbot</span>
            </div>
            <div className="flex gap-2 items-center">
              <div className="flex gap-1">
                <div
                  className="w-2 h-2 bg-primary rounded-full animate-bounce"
                  style={{ animationDelay: "0ms", animationDuration: "1.4s" }}
                />
                <div
                  className="w-2 h-2 bg-primary rounded-full animate-bounce"
                  style={{ animationDelay: "200ms", animationDuration: "1.4s" }}
                />
                <div
                  className="w-2 h-2 bg-primary rounded-full animate-bounce"
                  style={{ animationDelay: "400ms", animationDuration: "1.4s" }}
                />
              </div>
              <span className="text-sm text-muted-foreground italic">
                {getStatusText()}
              </span>
            </div>
            
            {reasoningSteps.length > 0 && (
              <div className="mt-3 space-y-2">
                {reasoningSteps.slice(-5).map((step, index) => {
                  const hasSQLCode = containsSQLCode(step);
                  
                  return (
                    <div key={index} className="text-xs">
                      <div className="flex items-start gap-2">
                        {getStepIcon(step)}
                        <div className="flex-1 min-w-0">
                          {hasSQLCode ? (
                            <div className="space-y-1">
                              <div className="text-muted-foreground">{step.split('\n')[0]}</div>
                              <div className="font-mono text-xs bg-muted/50 p-2 rounded border border-border overflow-x-auto">
                                {formatSQL(step)}
                              </div>
                            </div>
                          ) : (
                            <span className="text-muted-foreground">{step}</span>
                          )}
                        </div>
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

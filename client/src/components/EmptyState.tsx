import { useEffect, useState } from "react";
import { MessageSquare, Sparkles } from "lucide-react";
import { useQuery } from "@tanstack/react-query";

interface TopQuestion {
  questionText: string;
  count: number;
}

interface EmptyStateProps {
  onQuestionClick?: (question: string) => void;
}

export default function EmptyState({ onQuestionClick }: EmptyStateProps) {
  const [fallbackQuestions] = useState([
    "What are the current sales trends?",
    "Show me this month's revenue breakdown",
    "How does this year compare to last year?",
    "What are our top performing products?",
    "Give me a summary of key metrics",
    "Analyze profit margins by category",
  ]);

  // Fetch top questions from the backend
  const { data: topQuestions, isLoading } = useQuery<TopQuestion[]>({
    queryKey: ["/api/questions/top"],
    queryFn: async () => {
      const response = await fetch("/api/questions/top?days=30&limit=6", {
        headers: {
          "X-Session-Id": localStorage.getItem("sessionId") || "",
        },
      });
      if (!response.ok) {
        throw new Error("Failed to fetch top questions");
      }
      return response.json();
    },
    retry: false,
    refetchOnWindowFocus: false,
  });

  // Use top questions if available, otherwise use fallback
  const questionsToDisplay = topQuestions && topQuestions.length > 0
    ? topQuestions.map(q => q.questionText)
    : fallbackQuestions;

  const handleQuestionClick = (question: string) => {
    if (onQuestionClick) {
      onQuestionClick(question);
    }
  };

  return (
    <div className="flex flex-col items-center justify-center h-full px-4 py-8">
      <div className="max-w-4xl w-full">
        <h1 className="text-4xl font-semibold text-center text-foreground mb-4">
          PureCSGPT
        </h1>
        <p className="text-center text-muted-foreground mb-12">
          AI-powered chat with RAG, web search, and document analysis
        </p>

        <div className="flex flex-col items-center space-y-6">
          <div className="w-full">
            <div className="flex items-center justify-center gap-2 mb-4">
              {topQuestions && topQuestions.length > 0 ? (
                <>
                  <Sparkles className="w-5 h-5 text-primary" />
                  <h2 className="text-lg font-medium text-foreground">Most Asked Questions</h2>
                </>
              ) : (
                <>
                  <MessageSquare className="w-5 h-5 text-primary" />
                  <h2 className="text-lg font-medium text-foreground">Get Started</h2>
                </>
              )}
            </div>

            {isLoading ? (
              <div className="text-center text-muted-foreground">Loading questions...</div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3 w-full">
                {questionsToDisplay.map((question, i) => (
                  <div
                    key={i}
                    onClick={() => handleQuestionClick(question)}
                    className="bg-muted hover-elevate active-elevate-2 rounded-lg p-4 text-sm text-foreground cursor-pointer transition-all border border-border"
                    data-testid={`question-${i}`}
                  >
                    <div className="flex items-start gap-2">
                      <MessageSquare className="w-4 h-4 mt-0.5 text-muted-foreground flex-shrink-0" />
                      <span className="flex-1">{question}</span>
                    </div>
                  </div>
                ))}
              </div>
            )}

            {topQuestions && topQuestions.length > 0 && (
              <p className="text-xs text-muted-foreground text-center mt-4">
                Based on the last 30 days of usage
              </p>
            )}
          </div>

          <div className="max-w-2xl w-full mt-8 pt-8 border-t border-border">
            <h3 className="text-sm font-medium text-foreground text-center mb-3">Capabilities</h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-3 text-xs text-muted-foreground">
              <div className="text-center">
                Generate interactive charts and graphs
              </div>
              <div className="text-center">
                Upload and analyze documents (PDF, DOCX, XLSX)
              </div>
              <div className="text-center">
                Search the web for current information
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

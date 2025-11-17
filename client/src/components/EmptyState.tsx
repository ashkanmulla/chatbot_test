import { useEffect, useState } from "react";
import { MessageSquare, Sparkles, Lightbulb } from "lucide-react";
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
    <div className="flex flex-col items-center justify-center h-full px-4 md:px-6 py-6 md:py-8">
      <div className="max-w-3xl w-full">
        <div className="text-center mb-8 md:mb-16">
          <h1 
            className="text-2xl sm:text-3xl md:text-4xl font-bold mb-3 md:mb-4 bg-gradient-to-r from-primary via-primary/90 to-primary/80 dark:from-primary dark:via-primary/90 dark:to-primary/70 bg-clip-text text-transparent"
            data-testid="text-greeting"
          >
            Good to see you, CEO.
          </h1>
          <p className="text-lg sm:text-xl md:text-2xl font-semibold text-foreground" data-testid="text-business-pulse">
            Here's your business pulse for today.
          </p>
        </div>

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
                  <Lightbulb className="w-5 h-5 text-primary" />
                  <h2 className="text-lg font-medium text-foreground">Suggested Questions</h2>
                </>
              )}
            </div>

            {isLoading ? (
              <div className="text-center text-muted-foreground text-sm">Loading questions...</div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3 md:gap-4 w-full">
                {questionsToDisplay.map((question, i) => (
                  <div
                    key={i}
                    onClick={() => handleQuestionClick(question)}
                    className="bg-card hover-elevate active-elevate-2 rounded-lg md:rounded-xl p-4 md:p-5 text-sm text-foreground cursor-pointer transition-all border border-border shadow-sm"
                    data-testid={`question-${i}`}
                  >
                    <div className="flex items-start gap-2 md:gap-3">
                      <MessageSquare className="w-4 h-4 md:w-5 md:h-5 mt-0.5 text-primary flex-shrink-0" />
                      <span className="flex-1 leading-relaxed text-sm md:text-base">{question}</span>
                    </div>
                  </div>
                ))}
              </div>
            )}

            {topQuestions && topQuestions.length > 0 && (
              <p className="text-sm text-muted-foreground text-center mt-6">
                Based on the last 30 days
              </p>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

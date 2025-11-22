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
    "What trends should I investigate this week?",
    "Are there any budget variances requiring attention?",
    "Which metrics are declining and why?",
    "What opportunities am I missing?",
    "What risks should I be aware of?",
    "Where should I focus my attention today?",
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
    <div className="flex flex-col items-center justify-center h-full px-4 sm:px-6 py-6">
      <div className="max-w-3xl w-full">
        <div className="text-center mb-6 sm:mb-8">
          <h1 
            className="font-semibold mb-2 text-foreground"
            style={{ fontSize: 'clamp(1.5rem, 4vw, 2rem)' }}
            data-testid="text-greeting"
          >
            Good to see you, CEO.
          </h1>
          <p 
            className="text-muted-foreground" 
            style={{ fontSize: 'clamp(0.875rem, 2vw, 1rem)' }}
            data-testid="text-business-pulse"
          >
            Here's your business pulse for today.
          </p>
        </div>

        <div className="flex flex-col items-center">
          <div className="w-full">
            <div className="flex items-center justify-center gap-2 mb-3">
              {topQuestions && topQuestions.length > 0 ? (
                <>
                  <Sparkles className="w-4 h-4 text-primary" />
                  <h2 className="text-sm font-medium text-foreground">Most Asked Questions</h2>
                </>
              ) : (
                <>
                  <Lightbulb className="w-4 h-4 text-primary" />
                  <h2 className="text-sm font-medium text-foreground">Suggested Questions</h2>
                </>
              )}
            </div>

            {isLoading ? (
              <div className="text-center text-muted-foreground text-xs">Loading questions...</div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-2 w-full">
                {questionsToDisplay.map((question, i) => (
                  <div
                    key={i}
                    onClick={() => handleQuestionClick(question)}
                    className="bg-card hover-elevate active-elevate-2 rounded-md p-2.5 sm:p-3 text-foreground cursor-pointer transition-all border border-border min-h-[44px] flex items-center"
                    data-testid={`question-${i}`}
                  >
                    <div className="flex items-start gap-2 flex-1">
                      <MessageSquare className="w-3.5 h-3.5 mt-0.5 text-primary flex-shrink-0" />
                      <span className="flex-1 text-xs sm:text-sm leading-snug">{question}</span>
                    </div>
                  </div>
                ))}
              </div>
            )}

            {topQuestions && topQuestions.length > 0 && (
              <p className="text-xs text-muted-foreground text-center mt-3">
                Based on the last 30 days
              </p>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

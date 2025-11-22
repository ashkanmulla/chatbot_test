import { useState, useEffect } from "react";
import { ChevronDown, Check } from "lucide-react";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { Button } from "@/components/ui/button";
import { useQuery } from "@tanstack/react-query";

interface OllamaModel {
  id: string;
  name: string;
  description: string;
  provider?: string;
}

// Fallback models if API fails
const fallbackModels: OllamaModel[] = [
  {
    id: "llama3.2:3b",
    name: "Llama 3.2",
    description: "Meta's latest small model",
    provider: "ollama"
  },
  {
    id: "llama3.1:8b",
    name: "Llama 3.1",
    description: "State-of-the-art from Meta",
    provider: "ollama"
  },
  {
    id: "qwen2:7b",
    name: "Qwen 2",
    description: "General purpose model",
    provider: "ollama"
  },
];

interface ModelSelectorProps {
  selectedModel?: string;
  onModelChange?: (modelId: string) => void;
}

export default function ModelSelector({ selectedModel: externalSelectedModel, onModelChange }: ModelSelectorProps) {
  const [selectedModel, setSelectedModel] = useState(() => {
    // Try to load from localStorage, fallback to llama3.2
    const saved = localStorage.getItem("selected-ollama-model");
    return saved || "llama3.2";
  });

  // Fetch available models from API
  const { data: modelsData } = useQuery<{ models: OllamaModel[] }>({
    queryKey: ["/api/models"],
    refetchOnWindowFocus: false,
    retry: 1,
  });

  const availableModels = modelsData?.models || fallbackModels;

  useEffect(() => {
    if (externalSelectedModel) {
      setSelectedModel(externalSelectedModel);
    }
  }, [externalSelectedModel]);

  const handleModelSelect = (modelId: string) => {
    setSelectedModel(modelId);
    localStorage.setItem("selected-ollama-model", modelId);
    if (onModelChange) {
      onModelChange(modelId);
    }
  };

  const currentModel = availableModels.find((m) => m.id === selectedModel);
  
  // Group models by provider
  const ollamaModels = availableModels.filter(m => m.provider === "ollama");
  const gptModels = availableModels.filter(m => m.provider === "openai");

  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <button
          className="text-xs text-primary hover:underline"
          data-testid="button-model-select"
        >
          Change model
        </button>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="start" className="w-80">
        <DropdownMenuLabel className="text-xs text-muted-foreground">
          Select AI Model ({currentModel?.name || "None"})
        </DropdownMenuLabel>
        
        {/* Ollama Models Section */}
        {ollamaModels.length > 0 && (
          <>
            <div className="px-2 py-1.5 text-xs font-semibold text-muted-foreground">
              Local Ollama Models
            </div>
            {ollamaModels.map((model) => (
              <DropdownMenuItem
                key={model.id}
                onClick={() => handleModelSelect(model.id)}
                className="flex items-start gap-2 py-3 cursor-pointer"
                data-testid={`model-option-${model.id}`}
              >
                <div className="flex-1">
                  <div className="flex items-center gap-2">
                    <span className="font-medium text-foreground">{model.name}</span>
                    {selectedModel === model.id && (
                      <Check size={16} className="text-primary" />
                    )}
                  </div>
                  <p className="text-xs text-muted-foreground mt-0.5">{model.description}</p>
                </div>
              </DropdownMenuItem>
            ))}
          </>
        )}
        
        {/* GPT Models Section */}
        {gptModels.length > 0 && (
          <>
            <DropdownMenuSeparator />
            <div className="px-2 py-1.5 text-xs font-semibold text-muted-foreground">
              GPT OSS Models (OpenAI)
            </div>
            {gptModels.map((model) => (
              <DropdownMenuItem
                key={model.id}
                onClick={() => handleModelSelect(model.id)}
                className="flex items-start gap-2 py-3 cursor-pointer"
                data-testid={`model-option-${model.id}`}
              >
                <div className="flex-1">
                  <div className="flex items-center gap-2">
                    <span className="font-medium text-foreground">{model.name}</span>
                    {selectedModel === model.id && (
                      <Check size={16} className="text-primary" />
                    )}
                  </div>
                  <p className="text-xs text-muted-foreground mt-0.5">{model.description}</p>
                </div>
              </DropdownMenuItem>
            ))}
          </>
        )}
        
        <DropdownMenuSeparator />
        <DropdownMenuItem className="cursor-default text-xs text-muted-foreground">
          <span>
            {currentModel?.provider === "openai" 
              ? "Requires OpenAI API key in environment" 
              : `Run: ollama pull ${selectedModel}`}
          </span>
        </DropdownMenuItem>
      </DropdownMenuContent>
    </DropdownMenu>
  );
}

// Export fallbackModels for backward compatibility
export const ollamaModels = fallbackModels;
export type { OllamaModel };

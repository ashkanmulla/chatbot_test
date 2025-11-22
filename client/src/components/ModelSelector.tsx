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

// Fallback models if API fails (Ollama only)
const fallbackModels: OllamaModel[] = [
  {
    id: "llama3.2",
    name: "Llama 3.2 3B",
    description: "Fast, accurate for business queries",
    provider: "ollama"
  },
  {
    id: "llama3.1",
    name: "Llama 3.1 8B",
    description: "Balanced performance & accuracy",
    provider: "ollama"
  },
  {
    id: "mistral",
    name: "Mistral 7B",
    description: "Strong reasoning capabilities",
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
  
  // All models are Ollama (no GPT/OpenAI)
  const ollamaModels = availableModels;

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
          Select Ollama Model ({currentModel?.name || "llama3.2"})
        </DropdownMenuLabel>
        
        <div className="px-2 py-1.5 text-xs font-semibold text-primary">
          Local Ollama Models (SQL-backed, zero hallucination)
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
        
        <DropdownMenuSeparator />
        <DropdownMenuItem className="cursor-default text-xs text-muted-foreground">
          <span>Run: ollama pull {selectedModel}</span>
        </DropdownMenuItem>
      </DropdownMenuContent>
    </DropdownMenu>
  );
}

// Export fallbackModels for backward compatibility
export const ollamaModels = fallbackModels;
export type { OllamaModel };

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

// Fallback models if API fails (Hybrid: Ollama + Cloud)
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
    id: "gpt-oss-120b",
    name: "GPT OSS 120B",
    description: "Powerful open-source model for complex reasoning",
    provider: "ollama"
  },
  {
    id: "gpt-4.1",
    name: "GPT-4.1",
    description: "OpenAI's latest model - requires API key",
    provider: "openai"
  },
  {
    id: "gemini-2.5-pro",
    name: "Gemini 2.5 Pro",
    description: "Google's powerful model - requires API key",
    provider: "gemini"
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
  
  // Separate models by provider
  const ollamaModels = availableModels.filter((m) => m.provider === "ollama");
  const openaiModels = availableModels.filter((m) => m.provider === "openai");
  const geminiModels = availableModels.filter((m) => m.provider === "gemini");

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
          Select AI Model ({currentModel?.name || "llama3.2"})
        </DropdownMenuLabel>
        
        {/* Local Ollama Models */}
        <div className="px-2 py-1.5 text-xs font-semibold text-primary">
          Local Ollama Models (Strict database-only answers)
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
        
        {/* Cloud API Models */}
        {(openaiModels.length > 0 || geminiModels.length > 0) && (
          <>
            <DropdownMenuSeparator />
            <div className="px-2 py-1.5 text-xs font-semibold text-primary">
              Cloud API Models (Require API keys)
            </div>
          </>
        )}
        
        {openaiModels.map((model) => (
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
        
        {geminiModels.map((model) => (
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
          <span>
            {currentModel?.provider === "ollama" 
              ? `Run: ollama pull ${selectedModel}` 
              : `Add ${currentModel?.provider?.toUpperCase()}_API_KEY to .env`}
          </span>
        </DropdownMenuItem>
      </DropdownMenuContent>
    </DropdownMenu>
  );
}

// Export fallbackModels for backward compatibility
export const ollamaModels = fallbackModels;
export type { OllamaModel };

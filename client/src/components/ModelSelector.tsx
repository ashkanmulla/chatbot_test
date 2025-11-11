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

interface OllamaModel {
  id: string;
  name: string;
  description: string;
  size: string;
}

const ollamaModels: OllamaModel[] = [
  {
    id: "llama3.2",
    name: "Llama 3.2",
    description: "Meta's latest small model",
    size: "3B",
  },
  {
    id: "llama3.1",
    name: "Llama 3.1",
    description: "State-of-the-art from Meta",
    size: "8B",
  },
  {
    id: "mistral",
    name: "Mistral",
    description: "High-performing general model",
    size: "7B",
  },
  {
    id: "qwen2",
    name: "Qwen 2",
    description: "General purpose model",
    size: "7B",
  },
  {
    id: "phi3",
    name: "Phi-3",
    description: "Compact Microsoft model",
    size: "3.8B",
  },
  {
    id: "gemma2",
    name: "Gemma 2",
    description: "Lightweight from Google",
    size: "7B",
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

  const currentModel = ollamaModels.find((m) => m.id === selectedModel);

  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <Button
          variant="ghost"
          className="text-[#2F2F2F] hover:bg-[#F5F5F5] gap-1 font-medium"
          data-testid="button-model-select"
        >
          {currentModel?.name || "ChatGPT"}
          <ChevronDown size={16} />
        </Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="start" className="w-72">
        <DropdownMenuLabel className="text-xs text-[#8E8E8E]">
          Ollama Models
        </DropdownMenuLabel>
        {ollamaModels.map((model) => (
          <DropdownMenuItem
            key={model.id}
            onClick={() => handleModelSelect(model.id)}
            className="flex items-start gap-2 py-3 cursor-pointer"
            data-testid={`model-option-${model.id}`}
          >
            <div className="flex-1">
              <div className="flex items-center gap-2">
                <span className="font-medium text-[#2F2F2F]">{model.name}</span>
                <span className="text-xs text-[#8E8E8E]">({model.size})</span>
                {selectedModel === model.id && (
                  <Check size={16} className="text-[#10A37F]" />
                )}
              </div>
              <p className="text-xs text-[#8E8E8E] mt-0.5">{model.description}</p>
            </div>
          </DropdownMenuItem>
        ))}
        <DropdownMenuSeparator />
        <DropdownMenuItem className="cursor-pointer text-xs text-[#8E8E8E]">
          <span>Make sure to run: ollama pull {selectedModel}</span>
        </DropdownMenuItem>
      </DropdownMenuContent>
    </DropdownMenu>
  );
}

export { ollamaModels };
export type { OllamaModel };

import { useState } from "react";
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

interface Model {
  id: string;
  name: string;
  description: string;
}

const models: Model[] = [
  {
    id: "auto",
    name: "Auto",
    description: "Decides how long to think",
  },
  {
    id: "instant",
    name: "Instant",
    description: "Answers right away",
  },
  {
    id: "thinking",
    name: "Thinking",
    description: "Thinks longer for better answers",
  },
  {
    id: "pro",
    name: "Pro",
    description: "Research-grade intelligence",
  },
];

export default function ModelSelector() {
  const [selectedModel, setSelectedModel] = useState("auto");

  const currentModel = models.find((m) => m.id === selectedModel);

  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <Button
          variant="ghost"
          className="text-[#2F2F2F] hover:bg-[#F5F5F5] gap-1 font-medium"
          data-testid="button-model-select"
        >
          ChatGPT 5
          <ChevronDown size={16} />
        </Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="start" className="w-64">
        <DropdownMenuLabel className="text-xs text-[#8E8E8E]">
          GPT-5
        </DropdownMenuLabel>
        {models.map((model) => (
          <DropdownMenuItem
            key={model.id}
            onClick={() => setSelectedModel(model.id)}
            className="flex items-start gap-2 py-3 cursor-pointer"
          >
            <div className="flex-1">
              <div className="flex items-center gap-2">
                <span className="font-medium text-[#2F2F2F]">{model.name}</span>
                {selectedModel === model.id && (
                  <Check size={16} className="text-[#10A37F]" />
                )}
              </div>
              <p className="text-xs text-[#8E8E8E] mt-0.5">{model.description}</p>
            </div>
          </DropdownMenuItem>
        ))}
        <DropdownMenuSeparator />
        <DropdownMenuItem className="cursor-pointer">
          <span className="text-[#2F2F2F]">Legacy models</span>
          <ChevronDown size={14} className="ml-auto" />
        </DropdownMenuItem>
      </DropdownMenuContent>
    </DropdownMenu>
  );
}

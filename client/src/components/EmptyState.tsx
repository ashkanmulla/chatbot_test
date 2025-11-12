import { Sun, Zap, AlertTriangle } from "lucide-react";

export default function EmptyState() {
  const examples = [
    "Create a bar chart: Sales Jan 100, Feb 150, Mar 200",
    "Show me a line chart of temperature: Mon 20°C, Tue 22°C, Wed 25°C",
    "Make a pie chart: Apples 40%, Oranges 30%, Bananas 30%",
  ];

  const capabilities = [
    "Generate interactive charts and graphs automatically",
    "Upload and analyze documents (PDF, DOCX, XLSX, etc.)",
    "Search the web for current information",
  ];

  const limitations = [
    "May occasionally generate incorrect information",
    "May occasionally produce harmful instructions or biased content",
    "Limited knowledge of world and events after 2021",
  ];

  return (
    <div className="flex flex-col items-center justify-center h-full px-4 py-8">
      <div className="max-w-4xl w-full">
        <h1 className="text-4xl font-semibold text-center text-[#2F2F2F] mb-12">
          PureCSGPT
        </h1>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="flex flex-col items-center text-center space-y-4">
            <div className="w-8 h-8 flex items-center justify-center">
              <Sun className="w-6 h-6 text-[#2F2F2F]" />
            </div>
            <h2 className="text-lg font-medium text-[#2F2F2F]">Examples</h2>
            <div className="space-y-3 w-full">
              {examples.map((example, i) => (
                <div
                  key={i}
                  className="bg-[#F7F7F8] hover:bg-[#ECECEC] rounded-lg p-3 text-sm text-[#2F2F2F] cursor-pointer transition-colors"
                  data-testid={`example-${i}`}
                >
                  "{example}"
                </div>
              ))}
            </div>
          </div>

          <div className="flex flex-col items-center text-center space-y-4">
            <div className="w-8 h-8 flex items-center justify-center">
              <Zap className="w-6 h-6 text-[#2F2F2F]" />
            </div>
            <h2 className="text-lg font-medium text-[#2F2F2F]">Capabilities</h2>
            <div className="space-y-3 w-full">
              {capabilities.map((capability, i) => (
                <div
                  key={i}
                  className="bg-[#F7F7F8] rounded-lg p-3 text-sm text-[#2F2F2F]"
                  data-testid={`capability-${i}`}
                >
                  {capability}
                </div>
              ))}
            </div>
          </div>

          <div className="flex flex-col items-center text-center space-y-4">
            <div className="w-8 h-8 flex items-center justify-center">
              <AlertTriangle className="w-6 h-6 text-[#2F2F2F]" />
            </div>
            <h2 className="text-lg font-medium text-[#2F2F2F]">Limitations</h2>
            <div className="space-y-3 w-full">
              {limitations.map((limitation, i) => (
                <div
                  key={i}
                  className="bg-[#F7F7F8] rounded-lg p-3 text-sm text-[#2F2F2F]"
                  data-testid={`limitation-${i}`}
                >
                  {limitation}
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

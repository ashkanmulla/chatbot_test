export default function EmptyState() {
  const suggestions = [
    "Explain quantum computing like I'm 5 years old",
    "Write a Python script to analyze CSV files",
    "Suggest creative names for a tech startup",
    "Help me plan a week-long trip to Japan",
  ];

  return (
    <div className="flex flex-col items-center justify-center h-full px-4 py-8">
      <div className="max-w-2xl w-full space-y-8">
        <div className="text-center space-y-2">
          <div className="w-12 h-12 mx-auto rounded-full bg-[#10A37F] flex items-center justify-center text-white text-2xl font-bold">
            G
          </div>
          <h1 className="text-3xl font-semibold text-[#2F2F2F]">
            How can I help you today?
          </h1>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {suggestions.map((suggestion, index) => (
            <button
              key={index}
              className="p-4 text-left rounded-2xl border border-[#E5E5E5] hover:bg-[#F7F7F8] transition-colors group"
              onClick={() => console.log("Suggestion clicked:", suggestion)}
              data-testid={`suggestion-${index}`}
            >
              <p className="text-sm text-[#2F2F2F]">{suggestion}</p>
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}

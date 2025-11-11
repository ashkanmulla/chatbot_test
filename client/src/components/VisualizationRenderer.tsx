import { useMemo } from "react";
import { BarChart, Bar, LineChart, Line, PieChart, Pie, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, Cell } from "recharts";

interface VisualizationRendererProps {
  content: string;
}

const COLORS = ['#10A37F', '#0D8A6A', '#6B6B6B', '#8E8E8E', '#D1D1D1'];

export default function VisualizationRenderer({ content }: VisualizationRendererProps) {
  const visualizationData = useMemo(() => {
    // Try to extract JSON data for charts/graphs
    const jsonMatch = content.match(/```json\n([\s\S]*?)\n```/);
    if (jsonMatch) {
      try {
        const data = JSON.parse(jsonMatch[1]);
        return data;
      } catch {
        return null;
      }
    }

    // Try to detect table data
    const tableMatch = content.match(/\|(.+)\|/g);
    if (tableMatch && tableMatch.length > 2) {
      try {
        const headers = tableMatch[0].split('|').filter(h => h.trim());
        const rows = tableMatch.slice(2).map(row => {
          const cells = row.split('|').filter(c => c.trim());
          const obj: any = {};
          headers.forEach((header, index) => {
            obj[header.trim()] = cells[index]?.trim() || '';
          });
          return obj;
        });
        return { type: 'table', data: rows, headers };
      } catch {
        return null;
      }
    }

    return null;
  }, [content]);

  if (!visualizationData) {
    // No visualization data found, render as plain text
    return (
      <div className="text-[#2F2F2F] text-base leading-7 whitespace-pre-wrap break-words">
        {content}
      </div>
    );
  }

  // Render chart if data has chart type
  if (visualizationData.type === 'bar' && visualizationData.data) {
    return (
      <div className="space-y-4">
        {visualizationData.title && (
          <h3 className="text-lg font-semibold text-[#2F2F2F]">{visualizationData.title}</h3>
        )}
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={visualizationData.data}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey={visualizationData.xKey || "name"} />
            <YAxis />
            <Tooltip />
            <Legend />
            <Bar dataKey={visualizationData.yKey || "value"} fill="#10A37F" />
          </BarChart>
        </ResponsiveContainer>
      </div>
    );
  }

  if (visualizationData.type === 'line' && visualizationData.data) {
    return (
      <div className="space-y-4">
        {visualizationData.title && (
          <h3 className="text-lg font-semibold text-[#2F2F2F]">{visualizationData.title}</h3>
        )}
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={visualizationData.data}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey={visualizationData.xKey || "name"} />
            <YAxis />
            <Tooltip />
            <Legend />
            <Line type="monotone" dataKey={visualizationData.yKey || "value"} stroke="#10A37F" strokeWidth={2} />
          </LineChart>
        </ResponsiveContainer>
      </div>
    );
  }

  if (visualizationData.type === 'pie' && visualizationData.data) {
    return (
      <div className="space-y-4">
        {visualizationData.title && (
          <h3 className="text-lg font-semibold text-[#2F2F2F]">{visualizationData.title}</h3>
        )}
        <ResponsiveContainer width="100%" height={300}>
          <PieChart>
            <Pie
              data={visualizationData.data}
              dataKey={visualizationData.valueKey || "value"}
              nameKey={visualizationData.nameKey || "name"}
              cx="50%"
              cy="50%"
              outerRadius={100}
              label
            >
              {visualizationData.data.map((_: any, index: number) => (
                <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
              ))}
            </Pie>
            <Tooltip />
            <Legend />
          </PieChart>
        </ResponsiveContainer>
      </div>
    );
  }

  // Render table
  if (visualizationData.type === 'table') {
    return (
      <div className="overflow-x-auto">
        <table className="min-w-full divide-y divide-[#ECECEC]">
          <thead className="bg-[#F7F7F8]">
            <tr>
              {visualizationData.headers.map((header: string, index: number) => (
                <th
                  key={index}
                  className="px-4 py-3 text-left text-sm font-semibold text-[#2F2F2F]"
                >
                  {header}
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-[#ECECEC]">
            {visualizationData.data.map((row: any, rowIndex: number) => (
              <tr key={rowIndex} className="hover:bg-[#F7F7F8]">
                {visualizationData.headers.map((header: string, colIndex: number) => (
                  <td key={colIndex} className="px-4 py-3 text-sm text-[#2F2F2F]">
                    {row[header]}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    );
  }

  // Fallback to plain text
  return (
    <div className="text-[#2F2F2F] text-base leading-7 whitespace-pre-wrap break-words">
      {content}
    </div>
  );
}

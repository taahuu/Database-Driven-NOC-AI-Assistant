import React, { useState, useMemo } from 'react';
import { Download, Search, ArrowUpDown, ChevronDown, ChevronUp } from 'lucide-react';

export function DataTable({ data }) {
  if (!data || data.length === 0) return null;

  const [search, setSearch] = useState('');
  const [sortKey, setSortKey] = useState(null);
  const [sortOrder, setSortOrder] = useState('asc'); // asc | desc
  const [isOpen, setIsOpen] = useState(false);

  // Extract columns dynamically from object keys
  const columns = useMemo(() => {
    if (data.length === 0) return [];
    return Object.keys(data[0]);
  }, [data]);

  // Handle Sort Toggle
  const handleSort = (key) => {
    if (sortKey === key) {
      setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc');
    } else {
      setSortKey(key);
      setSortOrder('asc');
    }
  };

  // Filter and Sort Data
  const processedData = useMemo(() => {
    let result = [...data];

    // Apply local search filter across all fields
    if (search.trim() !== '') {
      const lowerSearch = search.toLowerCase();
      result = result.filter((row) =>
        Object.values(row).some(
          (val) => val !== null && String(val).toLowerCase().includes(lowerSearch)
        )
      );
    }

    // Apply Sorting
    if (sortKey) {
      result.sort((a, b) => {
        const valA = a[sortKey];
        const valB = b[sortKey];

        if (valA === null || valA === undefined) return 1;
        if (valB === null || valB === undefined) return -1;

        if (typeof valA === 'number' && typeof valB === 'number') {
          return sortOrder === 'asc' ? valA - valB : valB - valA;
        }

        const strA = String(valA).toLowerCase();
        const strB = String(valB).toLowerCase();
        return sortOrder === 'asc'
          ? strA.localeCompare(strB)
          : strB.localeCompare(strA);
      });
    }

    return result;
  }, [data, search, sortKey, sortOrder]);

  // Export as CSV helper
  const exportToCSV = () => {
    if (data.length === 0) return;
    const csvHeaders = columns.join(',');
    const csvRows = data.map((row) =>
      columns.map((col) => {
        const val = row[col];
        return val !== null && typeof val === 'object' ? `"${JSON.stringify(val).replace(/"/g, '""')}"` : `"${String(val).replace(/"/g, '""')}"`;
      }).join(',')
    );
    const csvContent = "data:text/csv;charset=utf-8," + [csvHeaders, ...csvRows].join('\n');
    const encodedUri = encodeURI(csvContent);
    const link = document.createElement("a");
    link.setAttribute("href", encodedUri);
    link.setAttribute("download", `noc_telemetry_${Date.now()}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  // Helper to format table cell values beautifully
  const formatCell = (col, val) => {
    if (val === null || val === undefined) return <span className="text-slate-600">-</span>;

    // Status styling
    if (col.toLowerCase().includes('status')) {
      const lowerStatus = String(val).toLowerCase();
      if (lowerStatus === 'up' || lowerStatus === 'active' || lowerStatus === 'healthy') {
        return (
          <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-noc-success/20 text-noc-success border border-noc-success/30">
            {val}
          </span>
        );
      } else if (lowerStatus === 'down' || lowerStatus === 'inactive' || lowerStatus === 'failed' || lowerStatus === 'unavailable') {
        return (
          <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-noc-danger/20 text-noc-danger border border-noc-danger/30">
            {val}
          </span>
        );
      } else if (lowerStatus === 'degraded' || lowerStatus === 'warning' || lowerStatus === 'error' || lowerStatus === 'high_latency' || lowerStatus === 'packet_loss') {
        return (
          <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-noc-warning/20 text-noc-warning border border-noc-warning/30">
            {val}
          </span>
        );
      }
    }

    // Number conversions
    if (typeof val === 'number') {
      if (col.includes('pct') || col.includes('usage') || col.includes('loss')) {
        return <span className="font-mono text-slate-100">{val.toFixed(2)}%</span>;
      }
      if (col.includes('temp')) {
        return <span className="font-mono text-slate-100">{val.toFixed(1)}°C</span>;
      }
      return <span className="font-mono text-slate-100">{val.toLocaleString()}</span>;
    }

    // ISO Datetime conversion
    if (typeof val === 'string' && val.includes('T') && !isNaN(Date.parse(val))) {
      return (
        <span className="text-slate-300 font-mono text-xs">
          {new Date(val).toLocaleString(undefined, { dateStyle: 'short', timeStyle: 'short' })}
        </span>
      );
    }

    return <span className="text-slate-200">{String(val)}</span>;
  };

  return (
    <div className="mt-3 border border-noc-border/80 rounded-xl overflow-hidden bg-slate-900/40">
      {/* Toggle Bar */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="w-full flex items-center justify-between px-4 py-2.5 bg-slate-800/40 hover:bg-slate-800/60 text-xs font-semibold text-slate-300 transition-colors"
      >
        <span className="flex items-center gap-2">
          <span>📊 Raw Query Results</span>
          <span className="py-0.5 px-2 bg-slate-800 text-noc-muted rounded-full font-mono text-[10px]">
            {data.length} records
          </span>
        </span>
        <span className="text-noc-muted">
          {isOpen ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
        </span>
      </button>

      {/* Expanded Table Grid */}
      {isOpen && (
        <div className="p-4 border-t border-noc-border/40 space-y-3">
          <div className="flex flex-col sm:flex-row gap-3 items-center justify-between">
            {/* Filter Search Input */}
            <div className="relative w-full sm:max-w-xs">
              <span className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-noc-muted">
                <Search size={14} />
              </span>
              <input
                type="text"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Filter table rows..."
                className="w-full bg-slate-950 border border-noc-border rounded-lg pl-9 pr-3 py-1.5 text-xs text-slate-300 focus:outline-none focus:border-noc-primary"
              />
            </div>
            
            {/* CSV Download Trigger */}
            <button
              onClick={exportToCSV}
              className="flex items-center gap-1.5 text-xs bg-slate-800 hover:bg-slate-700 text-slate-200 border border-noc-border py-1.5 px-3 rounded-lg transition-colors w-full sm:w-auto justify-center"
            >
              <Download size={14} />
              <span>Export CSV</span>
            </button>
          </div>

          <div className="overflow-x-auto rounded-lg border border-noc-border/60">
            <table className="min-w-full divide-y divide-noc-border">
              <thead className="bg-slate-950/60">
                <tr>
                  {columns.map((col) => (
                    <th
                      key={col}
                      scope="col"
                      onClick={() => handleSort(col)}
                      className="px-4 py-3 text-left text-[10px] font-bold text-noc-muted uppercase tracking-wider cursor-pointer hover:bg-slate-800/40 select-none"
                    >
                      <div className="flex items-center gap-1">
                        <span>{col.replace(/_/g, ' ')}</span>
                        <ArrowUpDown size={12} className="text-slate-500" />
                      </div>
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-noc-border/40 bg-slate-900/20 text-xs">
                {processedData.length > 0 ? (
                  processedData.map((row, rowIdx) => (
                    <tr key={rowIdx} className="hover:bg-slate-800/30 transition-colors">
                      {columns.map((col) => (
                        <td key={col} className="px-4 py-2.5 whitespace-nowrap align-middle">
                          {formatCell(col, row[col])}
                        </td>
                      ))}
                    </tr>
                  ))
                ) : (
                  <tr>
                    <td colSpan={columns.length} className="px-4 py-8 text-center text-noc-muted italic">
                      No matching records found.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}

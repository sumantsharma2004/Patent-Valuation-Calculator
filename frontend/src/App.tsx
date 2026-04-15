// Copyright (c) 2026 Gaurav Santhalia

import { useState } from "react";

type CurrencyCode = "USD" | "EUR";
type CurrencyChoice = "" | CurrencyCode;

type InputPayloadForm = {
  company_name: string;
  start_year: string;
  year_range: string;
  currency_code: CurrencyChoice;
  global_sales_start_musd: string;
  cagr_pct: string;
  market_share_decimal: string;
  royalty_rate_decimal: string;
  risk_adjusted_discount_rate_pct: string;
};

type InputPayloadApi = {
  company_name: string;
  start_year: number;
  year_range: number;
  currency_code: CurrencyCode;
  global_sales_start_musd: number;
  cagr_pct: number;
  market_share_decimal: number;
  royalty_rate_decimal: number;
  risk_adjusted_discount_rate_pct: number;
};

type TableRow = {
  metric: string;
  format: string;
  values: Array<number | string>;
};

type GeneratedTable = {
  years: number[];
  rows: TableRow[];
  currency_code: CurrencyCode;
  fx_selected_to_usd: number;
  fx_timestamp_utc: string;
};

type GenerateResponse = {
  input_payload: InputPayloadApi;
  generated_table: GeneratedTable;
};

const API_BASE = "";

const defaultInputs: InputPayloadForm = {
  company_name: "",
  start_year: "",
  year_range: "",
  currency_code: "",
  global_sales_start_musd: "",
  cagr_pct: "",
  market_share_decimal: "",
  royalty_rate_decimal: "",
  risk_adjusted_discount_rate_pct: "",
};

function currencySymbol(code: CurrencyCode) {
  return code === "EUR" ? "EUR" : "USD";
}

function formatCell(value: number | string, format: string, currencyCode: CurrencyCode) {
  if (typeof value !== "number") return String(value);
  if (format === "int") return value.toString();
  if (format === "percent_2") return `${value.toFixed(2)}%`;
  if (format === "number_4") return value.toFixed(4);
  if (format === "money_2") return `${currencySymbol(currencyCode)} ${value.toFixed(2)}`;
  return value.toFixed(2);
}

export function App() {
  const [inputs, setInputs] = useState<InputPayloadForm>(defaultInputs);
  const [table, setTable] = useState<GeneratedTable>({
    years: [],
    rows: [],
    currency_code: "USD",
    fx_selected_to_usd: 1,
    fx_timestamp_utc: "",
  });
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("Enter values and click Generate.");

  const normalizedCompanyName = inputs.company_name.trim();
  const hasAllFields =
    normalizedCompanyName.length > 0 &&
    inputs.start_year !== "" &&
    inputs.year_range !== "" &&
    inputs.currency_code !== "" &&
    inputs.global_sales_start_musd !== "" &&
    inputs.cagr_pct !== "" &&
    inputs.market_share_decimal !== "" &&
    inputs.royalty_rate_decimal !== "" &&
    inputs.risk_adjusted_discount_rate_pct !== "";

  const canGenerate = hasAllFields && !busy;
  const canDownloadPdf = hasAllFields && !busy;

  const updateNumberField = (key: Exclude<keyof InputPayloadForm, "currency_code" | "company_name">, value: string) => {
    setInputs((prev) => ({ ...prev, [key]: value }));
  };

  const toPayload = (): { input_payload: InputPayloadApi } | null => {
    if (!hasAllFields || inputs.currency_code === "") return null;

    const payload: InputPayloadApi = {
      company_name: normalizedCompanyName,
      start_year: Number(inputs.start_year),
      year_range: Number(inputs.year_range),
      currency_code: inputs.currency_code,
      global_sales_start_musd: Number(inputs.global_sales_start_musd),
      cagr_pct: Number(inputs.cagr_pct),
      market_share_decimal: Number(inputs.market_share_decimal),
      royalty_rate_decimal: Number(inputs.royalty_rate_decimal),
      risk_adjusted_discount_rate_pct: Number(inputs.risk_adjusted_discount_rate_pct),
    };

    if (Object.values(payload).some((v) => typeof v === "number" && Number.isNaN(v))) {
      return null;
    }

    return { input_payload: payload };
  };

  const generate = async () => {
    if (!canGenerate) return;
    const payload = toPayload();
    if (!payload) {
      setMessage("Please fill all inputs with valid values.");
      return;
    }

    setBusy(true);
    setMessage("Generating...");
    try {
      const res = await fetch(`${API_BASE}/api/generate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: "Failed to generate" }));
        throw new Error(err.detail ?? "Failed to generate");
      }
      const data: GenerateResponse = await res.json();
      setTable(data.generated_table);
      setMessage("Generated successfully. Table updated.");
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Unexpected error during generation.");
    } finally {
      setBusy(false);
    }
  };

  const downloadPdf = async () => {
    if (!canDownloadPdf) return;
    const payload = toPayload();
    if (!payload) {
      setMessage("Please fill all inputs with valid values.");
      return;
    }

    setBusy(true);
    setMessage("Generating PDF...");
    try {
      const res = await fetch(`${API_BASE}/api/generate-pdf`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: "PDF export failed" }));
        throw new Error(err.detail ?? "PDF export failed");
      }
      const blob = await res.blob();
      const contentDisposition = res.headers.get("Content-Disposition");
      const match = contentDisposition?.match(/filename=([^;]+)/i);
      const filename = (match?.[1] ?? "patent_valuation.pdf").replace(/"/g, "");

      const url = window.URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = filename;
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
      setMessage("PDF downloaded successfully.");
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Unexpected error during PDF export.");
    } finally {
      setBusy(false);
    }
  };

  const tableTitle = normalizedCompanyName
    ? `${normalizedCompanyName} - Patent Valuation Summary`
    : "Patent Valuation Summary";

  return (
    <div className="page">
      <header className="hero">
        <h1>Patent Valuation Calculator</h1>
        <p>Forward valuation workflow with real-time currency conversion and PDF export.</p>
      </header>

      <section className="card">
        <h2>Input Section</h2>

        <div className="company-row">
          <label>
            Company Name
            <input
              type="text"
              maxLength={120}
              value={inputs.company_name}
              onChange={(e) => setInputs((prev) => ({ ...prev, company_name: e.target.value }))}
              onBlur={(e) => setInputs((prev) => ({ ...prev, company_name: e.target.value.trim() }))}
              placeholder="Enter company name"
              required
            />
          </label>
        </div>

        <div className="row-grid five">
          <label>
            Start Year
            <input type="number" value={inputs.start_year} onChange={(e) => updateNumberField("start_year", e.target.value)} />
          </label>
          <label>
            Year Range
            <input type="number" value={inputs.year_range} onChange={(e) => updateNumberField("year_range", e.target.value)} />
          </label>
          <label>
            Currency
            <select value={inputs.currency_code} onChange={(e) => setInputs((prev) => ({ ...prev, currency_code: e.target.value as CurrencyChoice }))}>
              <option value="">Select</option>
              <option value="USD">USD</option>
              <option value="EUR">EUR</option>
            </select>
          </label>
          <label>
            Global Sales Year-1 (Million)
            <input
              type="number"
              step="0.01"
              value={inputs.global_sales_start_musd}
              onChange={(e) => updateNumberField("global_sales_start_musd", e.target.value)}
            />
          </label>
          <label>
            CAGR (%)
            <input type="number" step="0.01" value={inputs.cagr_pct} onChange={(e) => updateNumberField("cagr_pct", e.target.value)} />
          </label>
        </div>

        <div className="row-grid three">
          <label>
            Market Share (decimal or %)
            <input
              type="number"
              step="any"
              value={inputs.market_share_decimal}
              onChange={(e) => updateNumberField("market_share_decimal", e.target.value)}
            />
          </label>
          <label>
            Royalty Rate (decimal or %)
            <input
              type="number"
              step="any"
              value={inputs.royalty_rate_decimal}
              onChange={(e) => updateNumberField("royalty_rate_decimal", e.target.value)}
            />
          </label>
          <label>
            Risk Adjusted Discount Rate (%)
            <input
              type="number"
              step="0.01"
              value={inputs.risk_adjusted_discount_rate_pct}
              onChange={(e) => updateNumberField("risk_adjusted_discount_rate_pct", e.target.value)}
            />
          </label>
        </div>

        <div className="actions">
          <button onClick={generate} disabled={!canGenerate}>Generate / Regenerate</button>
          <button className="secondary" onClick={downloadPdf} disabled={!canDownloadPdf}>Download PDF</button>
        </div>

        <p className="meta">FX ({table.currency_code}{"->"}USD): {table.fx_selected_to_usd} | Updated: {table.fx_timestamp_utc || "-"}</p>
        <p className="message">{message}</p>
      </section>

      <section className="card">
        <h2>{tableTitle}</h2>
        <table>
          <thead>
            <tr>
              <th>Metric</th>
              {table.years.map((year) => (
                <th key={year}>{year}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {table.rows.length === 0 ? (
              <tr>
                <td colSpan={Math.max(2, table.years.length + 1)}>No generated data yet.</td>
              </tr>
            ) : (
              table.rows.map((row) => (
                <tr key={row.metric}>
                  <td>{row.metric}</td>
                  {row.values.map((value, idx) => (
                    <td key={`${row.metric}-${idx}`}>{formatCell(value, row.format, table.currency_code)}</td>
                  ))}
                </tr>
              ))
            )}
          </tbody>
        </table>
      </section>
    </div>
  );
}

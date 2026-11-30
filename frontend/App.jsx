import { useCallback, useEffect, useState } from "react";
import { create, list, remove, setStatus } from "./src/api.js";

const LEAD_STATUS = ["new", "contacted", "qualified", "converted", "lost"];
const APPT_STATUS = ["scheduled", "completed", "cancelled"];
const PRIORITY = ["low", "medium", "high"];
const blankToNull = (v) => v.trim() || null;
const asOptions = (items) => items.map((v) => ({ value: v, label: v }));

function useApiData() {
  const [data, setData] = useState({ customers: [], leads: [], appointments: [] });
  const [toast, setToast] = useState(null);

  const notify = (text, error = false) => {
    setToast({ text, error });
    setTimeout(() => setToast(null), 4000);
  };

  const reload = useCallback(async () => {
    try {
      const [customers, leads, appointments] = await Promise.all([
        list("customers"),
        list("leads"),
        list("appointments"),
      ]);
      setData({ customers, leads, appointments });
    } catch (e) {
      notify(e.message, true);
    }
  }, []);

  useEffect(() => {
    reload();
  }, [reload]);

  // Runs an API action, shows the outcome, refreshes the lists. Returns true on success.
  const run = async (action, okText) => {
    try {
      await action();
      notify(okText);
      await reload();
      return true;
    } catch (e) {
      notify(e.message, true);
      await reload();
      return false;
    }
  };

  return { data, toast, run };
}

function Form({ fields, submitLabel, onSubmit }) {
  const initial = Object.fromEntries(fields.map((f) => [f.name, f.default ?? ""]));
  const [values, setValues] = useState(initial);
  const set = (name) => (e) => setValues({ ...values, [name]: e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    if (await onSubmit(values)) setValues(initial);
  };

  return (
    <form onSubmit={submit}>
      {fields.map((f) => (
        <label key={f.name} className={f.full ? "full" : ""}>
          {f.label}
          {f.type === "select" ? (
            <select value={values[f.name]} onChange={set(f.name)} required={f.required}>
              {f.options.map((o) => (
                <option key={o.value} value={o.value}>{o.label}</option>
              ))}
            </select>
          ) : f.type === "textarea" ? (
            <textarea value={values[f.name]} onChange={set(f.name)} />
          ) : (
            <input
              type={f.type || "text"}
              value={values[f.name]}
              onChange={set(f.name)}
              required={f.required}
              placeholder={f.placeholder}
            />
          )}
        </label>
      ))}
      <button className="primary">{submitLabel}</button>
    </form>
  );
}

function Table({ headers, rows, empty }) {
  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>{headers.map((h) => <th key={h}>{h}</th>)}</tr>
        </thead>
        <tbody>
          {rows.length === 0 && (
            <tr><td className="empty" colSpan={headers.length}>{empty}</td></tr>
          )}
          {rows.map((r) => (
            <tr key={r.key}>{r.cells.map((c, i) => <td key={i}>{c}</td>)}</tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

const StatusSelect = ({ value, options, onChange }) => (
  <select value={value} onChange={(e) => onChange(e.target.value)}>
    {options.map((o) => <option key={o}>{o}</option>)}
  </select>
);

function Customers({ data, run }) {
  const fields = [
    { name: "full_name", label: "Full name", required: true },
    { name: "email", label: "Email", type: "email", required: true },
    { name: "phone", label: "Phone", placeholder: "+234 803 123 4567" },
    { name: "company", label: "Company" },
    { name: "notes", label: "Notes", type: "textarea", full: true },
  ];
  const add = (v) =>
    run(
      () => create("customers", {
        full_name: v.full_name,
        email: v.email,
        phone: blankToNull(v.phone),
        company: blankToNull(v.company),
        notes: blankToNull(v.notes),
      }),
      "Customer added",
    );
  const del = (c) =>
    window.confirm(`Delete ${c.full_name} and all their leads and appointments?`) &&
    run(() => remove("customers", c.id), "Customer deleted");

  return (
    <>
      <Form fields={fields} submitLabel="Add customer" onSubmit={add} />
      <Table
        headers={["ID", "Name", "Email", "Phone", "Company", ""]}
        empty="No customers yet."
        rows={data.customers.map((c) => ({
          key: c.id,
          cells: [c.id, c.full_name, c.email, c.phone, c.company,
            <button className="danger" onClick={() => del(c)}>Delete</button>],
        }))}
      />
    </>
  );
}

const customerOptions = (customers) => [
  { value: "", label: customers.length ? "Select a customer" : "Create a customer first" },
  ...customers.map((c) => ({ value: String(c.id), label: c.full_name })),
];

function Leads({ data, run, nameOf }) {
  const fields = [
    { name: "customer_id", label: "Customer", type: "select", required: true, options: customerOptions(data.customers) },
    { name: "source", label: "Source", required: true, placeholder: "website, referral..." },
    { name: "service_requested", label: "Service requested", required: true },
    { name: "priority", label: "Priority", type: "select", default: "medium", options: asOptions(PRIORITY) },
    { name: "message", label: "Message", type: "textarea", full: true },
  ];
  const add = (v) =>
    run(
      () => create("leads", {
        customer_id: Number(v.customer_id),
        source: v.source,
        service_requested: v.service_requested,
        priority: v.priority,
        message: blankToNull(v.message),
      }),
      "Lead added",
    );

  return (
    <>
      <Form fields={fields} submitLabel="Add lead" onSubmit={add} />
      <Table
        headers={["ID", "Customer", "Source", "Service", "Priority", "Status"]}
        empty="No leads yet."
        rows={data.leads.map((l) => ({
          key: l.id,
          cells: [l.id, nameOf(l.customer_id), l.source, l.service_requested,
            <span className={`badge p-${l.priority}`}>{l.priority}</span>,
            <StatusSelect value={l.status} options={LEAD_STATUS}
              onChange={(s) => run(() => setStatus("leads", l.id, s), "Status updated")} />],
        }))}
      />
    </>
  );
}

function Appointments({ data, run, nameOf }) {
  const fields = [
    { name: "customer_id", label: "Customer", type: "select", required: true, options: customerOptions(data.customers) },
    { name: "title", label: "Title", required: true },
    { name: "scheduled_at", label: "Date and time", type: "datetime-local", required: true },
    { name: "description", label: "Description", type: "textarea", full: true },
  ];
  const add = (v) =>
    run(
      () => create("appointments", {
        customer_id: Number(v.customer_id),
        title: v.title,
        description: blankToNull(v.description),
        // datetime-local has no timezone; toISOString() sends it as UTC, which the API requires.
        scheduled_at: new Date(v.scheduled_at).toISOString(),
      }),
      "Appointment added",
    );

  return (
    <>
      <Form fields={fields} submitLabel="Add appointment" onSubmit={add} />
      <Table
        headers={["ID", "Customer", "Title", "When", "Status"]}
        empty="No appointments yet."
        rows={data.appointments.map((a) => ({
          key: a.id,
          cells: [a.id, nameOf(a.customer_id), a.title,
            new Date(a.scheduled_at).toLocaleString(),
            <StatusSelect value={a.status} options={APPT_STATUS}
              onChange={(s) => run(() => setStatus("appointments", a.id, s), "Status updated")} />],
        }))}
      />
    </>
  );
}

const TABS = ["Customers", "Leads", "Appointments"];

export default function App() {
  const { data, toast, run } = useApiData();
  const [tab, setTab] = useState("Customers");
  const nameOf = (id) => data.customers.find((c) => c.id === id)?.full_name ?? `#${id}`;

  const stats = [
    ["Customers", data.customers.length],
    ["New leads", data.leads.filter((l) => l.status === "new").length],
    ["Scheduled appointments", data.appointments.filter((a) => a.status === "scheduled").length],
  ];
  const props = { data, run, nameOf };

  return (
    <div className="layout">
      <aside>
        <h1>Belas Automation</h1>
        {TABS.map((t) => (
          <button key={t} className={t === tab ? "nav on" : "nav"} onClick={() => setTab(t)}>{t}</button>
        ))}
        <a href="/docs" target="_blank" rel="noreferrer">API docs ↗</a>
      </aside>
      <main>
        <div className="stats">
          {stats.map(([label, n]) => (
            <div className="card" key={label}><b>{n}</b><span>{label}</span></div>
          ))}
        </div>
        <section className="card">
          <h2>{tab}</h2>
          {tab === "Customers" && <Customers {...props} />}
          {tab === "Leads" && <Leads {...props} />}
          {tab === "Appointments" && <Appointments {...props} />}
        </section>
      </main>
      {toast && <div className={toast.error ? "toast err" : "toast"}>{toast.text}</div>}
    </div>
  );
}

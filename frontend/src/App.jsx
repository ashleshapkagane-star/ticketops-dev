
import { useEffect, useMemo, useState } from "react";
import "./App.css";

const API_URL = "http://localhost:8000";

function App() {
  const [tickets, setTickets] = useState([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [showForm, setShowForm] = useState(false);
  const [selectedTicket, setSelectedTicket] = useState(null);

  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("all");
  const [priorityFilter, setPriorityFilter] = useState("all");

  async function fetchTickets() {
    try {
      const response = await fetch(`${API_URL}/tickets`);
      if (!response.ok) throw new Error("Failed to fetch tickets");
      setTickets(await response.json());
      setError("");
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    fetchTickets();
  }, []);

  async function createTicket(e) {
    e.preventDefault();
    setSaving(true);
    setError("");

    try {
      const response = await fetch(`${API_URL}/tickets`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title, description }),
      });

      if (!response.ok) throw new Error("Could not create ticket");

      setTitle("");
      setDescription("");
      setShowForm(false);
      await fetchTickets();
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  }

  async function updateTicket(ticketId, field, value) {
    setError("");

    try {
      const response = await fetch(
        `${API_URL}/tickets/${ticketId}/${field}`,
        {
          method: "PATCH",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ [field]: value }),
        }
      );

      if (!response.ok) throw new Error(`Failed to update ${field}`);
      await fetchTickets();
    } catch (err) {
      setError(err.message);
    }
  }

  async function deleteTicket(ticketId) {
    if (!window.confirm(`Delete ticket #${ticketId}? This cannot be undone.`)) {
      return;
    }

    try {
      const response = await fetch(`${API_URL}/tickets/${ticketId}`, {
        method: "DELETE",
      });

      if (!response.ok) throw new Error("Could not delete ticket");

      setSelectedTicket(null);
      await fetchTickets();
    } catch (err) {
      setError(err.message);
    }
  }

  const stats = [
    { label: "Total Tickets", value: tickets.length },
    { label: "Open Tickets", value: tickets.filter(t => t.status === "open").length },
    { label: "In Progress", value: tickets.filter(t => t.status === "in_progress").length },
    { label: "Resolved", value: tickets.filter(t => t.status === "resolved").length },
  ];

  const filteredTickets = useMemo(() => {
    return tickets.filter(ticket => {
      const text = `${ticket.title} ${ticket.description}`.toLowerCase();
      return (
        text.includes(search.toLowerCase()) &&
        (statusFilter === "all" || ticket.status === statusFilter) &&
        (priorityFilter === "all" || ticket.priority === priorityFilter)
      );
    });
  }, [tickets, search, statusFilter, priorityFilter]);

  return (
    <div className="app">
      <aside className="sidebar">
        <h2>🎫 TicketOps</h2>
        <p className="active">Dashboard</p>
        <p>All Tickets</p>
        <div className="sidebar-footer">Helpdesk Portal</div>
      </aside>

      <main className="main">
        <header className="page-header">
          <div>
            <h1>Dashboard</h1>
            <p>IT Service Management Overview</p>
          </div>
          <button className="primary-button" onClick={() => setShowForm(!showForm)}>
            {showForm ? "Cancel" : "+ Create Ticket"}
          </button>
        </header>

        {error && <div className="error">{error}</div>}

        {showForm && (
          <section className="ticket-section">
            <h2>Create New Ticket</h2>
            <form onSubmit={createTicket} className="ticket-form">
              <label>Ticket Title</label>
              <input value={title} onChange={e => setTitle(e.target.value)}
                placeholder="e.g. VPN not working" required />

              <label>Description</label>
              <textarea value={description}
                onChange={e => setDescription(e.target.value)}
                placeholder="Describe the issue..." required />

              <button type="submit" disabled={saving}>
                {saving ? "Creating..." : "Submit Ticket"}
              </button>
            </form>
          </section>
        )}

        <section className="stats">
          {stats.map(stat => (
            <div className="stat-card" key={stat.label}>
              <p>{stat.label}</p>
              <h2>{stat.value}</h2>
            </div>
          ))}
        </section>

        <section className="ticket-section">
          <div className="section-header">
            <div>
              <h2>All Tickets</h2>
              <p>Manage and track IT support requests</p>
            </div>
            <span className="ticket-count">
              {filteredTickets.length} of {tickets.length}
            </span>
          </div>

          <div className="filters">
            <input placeholder="Search tickets..." value={search}
              onChange={e => setSearch(e.target.value)} />

            <select value={statusFilter} onChange={e => setStatusFilter(e.target.value)}>
              <option value="all">All Statuses</option>
              <option value="open">Open</option>
              <option value="in_progress">In Progress</option>
              <option value="resolved">Resolved</option>
              <option value="closed">Closed</option>
            </select>

            <select value={priorityFilter} onChange={e => setPriorityFilter(e.target.value)}>
              <option value="all">All Priorities</option>
              <option value="P1">P1</option>
              <option value="P2">P2</option>
              <option value="P3">P3</option>
              <option value="P4">P4</option>
            </select>
          </div>

          {loading ? <p>Loading tickets...</p> : (
            <div className="table-wrapper">
              <table>
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Ticket</th>
                    <th>Category</th>
                    <th>Priority</th>
                    <th>Status</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {filteredTickets.map(ticket => (
                    <tr key={ticket.id}>
                      <td>#{ticket.id}</td>
                      <td>
                        <strong>{ticket.title}</strong>
                        <small className="ticket-description">{ticket.description}</small>
                      </td>
                      <td>{ticket.category}</td>
                      <td>
                        <select className={`priority-select ${ticket.priority.toLowerCase()}`}
                          value={ticket.priority}
                          onChange={e => updateTicket(ticket.id, "priority", e.target.value)}>
                          <option value="P1">P1 - Critical</option>
                          <option value="P2">P2 - High</option>
                          <option value="P3">P3 - Medium</option>
                          <option value="P4">P4 - Low</option>
                        </select>
                      </td>
                      <td>
                        <select className="status-select" value={ticket.status}
                          onChange={e => updateTicket(ticket.id, "status", e.target.value)}>
                          <option value="open">Open</option>
                          <option value="in_progress">In Progress</option>
                          <option value="resolved">Resolved</option>
                          <option value="closed">Closed</option>
                        </select>
                      </td>
                      <td>
                        <button className="small-button"
                          onClick={() => setSelectedTicket(ticket)}>
                          Details
                        </button>
                      </td>
                    </tr>
                  ))}

                  {filteredTickets.length === 0 && (
                    <tr>
                      <td colSpan="6" className="empty-state">No tickets found.</td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          )}
        </section>

        {selectedTicket && (
          <div className="modal-backdrop" onClick={() => setSelectedTicket(null)}>
            <section className="ticket-modal" onClick={e => e.stopPropagation()}>
              <div className="section-header">
                <h2>Ticket #{selectedTicket.id}</h2>
                <button className="close-button" onClick={() => setSelectedTicket(null)}>
                  ✕
                </button>
              </div>
              <h3>{selectedTicket.title}</h3>
              <p>{selectedTicket.description}</p>
              <div className="detail-row"><strong>Category:</strong> {selectedTicket.category}</div>
              <div className="detail-row"><strong>Priority:</strong> {selectedTicket.priority}</div>
              <div className="detail-row"><strong>Status:</strong> {selectedTicket.status}</div>
              <div className="modal-actions">
                <button className="danger-button"
                  onClick={() => deleteTicket(selectedTicket.id)}>
                  Delete Ticket
                </button>
                <button onClick={() => setSelectedTicket(null)}>Close</button>
              </div>
            </section>
          </div>
        )}
      </main>
    </div>
  );
}

export default App;

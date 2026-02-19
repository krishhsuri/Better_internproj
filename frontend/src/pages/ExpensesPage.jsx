import { useState, useEffect } from 'react';
import { expensesAPI, categoriesAPI } from '../api/client';

export default function ExpensesPage() {
  const [expenses, setExpenses] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [editingExpense, setEditingExpense] = useState(null);
  const [toast, setToast] = useState(null);

  // Filters
  const [filterCategory, setFilterCategory] = useState('');
  const [filterStartDate, setFilterStartDate] = useState('');
  const [filterEndDate, setFilterEndDate] = useState('');

  // Form
  const [form, setForm] = useState({ amount: '', description: '', date: new Date().toISOString().split('T')[0], category_id: '' });

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setLoading(true);
    try {
      const [expRes, catRes] = await Promise.all([expensesAPI.list(), categoriesAPI.list()]);
      setExpenses(expRes.data);
      setCategories(catRes.data);
    } catch (err) {
      showToast('Failed to load data', 'error');
    } finally {
      setLoading(false);
    }
  };

  const applyFilters = async () => {
    setLoading(true);
    try {
      const params = {};
      if (filterCategory) params.category_id = filterCategory;
      if (filterStartDate) params.start_date = filterStartDate;
      if (filterEndDate) params.end_date = filterEndDate;
      const { data } = await expensesAPI.list(params);
      setExpenses(data);
    } catch (err) {
      showToast('Failed to filter expenses', 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    const payload = {
      amount: parseFloat(form.amount),
      description: form.description,
      date: form.date,
      category_id: form.category_id ? parseInt(form.category_id) : null,
    };

    try {
      if (editingExpense) {
        await expensesAPI.update(editingExpense.id, payload);
        showToast('Expense updated');
      } else {
        await expensesAPI.create(payload);
        showToast('Expense created');
      }
      closeModal();
      loadData();
    } catch (err) {
      showToast(err.response?.data?.message || 'Failed to save expense', 'error');
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Delete this expense?')) return;
    try {
      await expensesAPI.delete(id);
      showToast('Expense deleted');
      loadData();
    } catch (err) {
      showToast('Failed to delete', 'error');
    }
  };

  const openCreate = () => {
    setEditingExpense(null);
    setForm({ amount: '', description: '', date: new Date().toISOString().split('T')[0], category_id: '' });
    setShowModal(true);
  };

  const openEdit = (expense) => {
    setEditingExpense(expense);
    setForm({
      amount: expense.amount.toString(),
      description: expense.description,
      date: expense.date,
      category_id: expense.category_id ? expense.category_id.toString() : '',
    });
    setShowModal(true);
  };

  const closeModal = () => {
    setShowModal(false);
    setEditingExpense(null);
  };

  const showToast = (message, type = 'success') => {
    setToast({ message, type });
    setTimeout(() => setToast(null), 3000);
  };

  const totalSpent = expenses.reduce((sum, e) => sum + e.amount, 0);

  if (loading && expenses.length === 0) {
    return <div className="loading-spinner"><div className="spinner" /></div>;
  }

  return (
    <div>
      <div className="page-header">
        <h1>Expenses</h1>
        <button className="btn btn-primary" onClick={openCreate}>+ Add Expense</button>
      </div>

      {/* Filters */}
      <div className="filters-bar">
        <select className="form-input" value={filterCategory} onChange={(e) => setFilterCategory(e.target.value)}>
          <option value="">All Categories</option>
          {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
        </select>
        <input type="date" className="form-input" value={filterStartDate} onChange={(e) => setFilterStartDate(e.target.value)} placeholder="Start date" />
        <input type="date" className="form-input" value={filterEndDate} onChange={(e) => setFilterEndDate(e.target.value)} placeholder="End date" />
        <button className="btn btn-secondary" onClick={applyFilters}>Apply</button>
        <button className="btn btn-secondary" onClick={() => { setFilterCategory(''); setFilterStartDate(''); setFilterEndDate(''); loadData(); }}>Clear</button>
      </div>

      {/* Expense Table */}
      <div className="table-container">
        <div className="table-header">
          <h3>Recent Expenses</h3>
          <span style={{ color: 'var(--text-secondary)', fontSize: '0.875rem' }}>
            Total: <strong style={{ color: 'var(--text-primary)' }}>${totalSpent.toFixed(2)}</strong>
          </span>
        </div>

        {expenses.length > 0 ? (
          <table>
            <thead>
              <tr>
                <th>Date</th>
                <th>Description</th>
                <th>Category</th>
                <th>Amount</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {expenses.map((exp) => (
                <tr key={exp.id}>
                  <td>{exp.date}</td>
                  <td>
                    {exp.description}
                    {exp.ai_suggested_category_name && !exp.category_id && (
                      <span className="ai-badge">✨ AI: {exp.ai_suggested_category_name}</span>
                    )}
                  </td>
                  <td>
                    {exp.category_name ? (
                      <span className="category-badge">
                        <span className="category-dot" style={{ background: exp.category_color }} />
                        {exp.category_name}
                      </span>
                    ) : (
                      <span style={{ color: 'var(--text-muted)' }}>Uncategorized</span>
                    )}
                  </td>
                  <td className="amount-cell">${exp.amount.toFixed(2)}</td>
                  <td>
                    <button className="btn btn-secondary btn-sm" onClick={() => openEdit(exp)} style={{ marginRight: 6 }}>Edit</button>
                    <button className="btn btn-danger btn-sm" onClick={() => handleDelete(exp.id)}>Delete</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <div className="empty-state">
            <div className="empty-icon">💸</div>
            <h3>No expenses yet</h3>
            <p>Click "Add Expense" to start tracking your spending.</p>
          </div>
        )}
      </div>

      {/* Modal */}
      {showModal && (
        <div className="modal-overlay" onClick={closeModal}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <h3>{editingExpense ? 'Edit Expense' : 'Add Expense'}</h3>
            <form onSubmit={handleSubmit}>
              <div className="form-group">
                <label htmlFor="exp-amount">Amount ($)</label>
                <input id="exp-amount" type="number" step="0.01" min="0.01" className="form-input" value={form.amount} onChange={(e) => setForm({ ...form, amount: e.target.value })} required />
              </div>
              <div className="form-group">
                <label htmlFor="exp-desc">Description</label>
                <input id="exp-desc" type="text" className="form-input" placeholder="e.g., Coffee at Starbucks" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} required />
              </div>
              <div className="form-group">
                <label htmlFor="exp-date">Date</label>
                <input id="exp-date" type="date" className="form-input" value={form.date} onChange={(e) => setForm({ ...form, date: e.target.value })} required />
              </div>
              <div className="form-group">
                <label htmlFor="exp-category">Category</label>
                <select id="exp-category" className="form-input" value={form.category_id} onChange={(e) => setForm({ ...form, category_id: e.target.value })}>
                  <option value="">No category (AI will suggest)</option>
                  {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
                </select>
              </div>
              <div className="modal-actions">
                <button type="button" className="btn btn-secondary" onClick={closeModal}>Cancel</button>
                <button type="submit" className="btn btn-primary">{editingExpense ? 'Update' : 'Add Expense'}</button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Toast */}
      {toast && <div className={`toast toast-${toast.type}`}>{toast.message}</div>}
    </div>
  );
}

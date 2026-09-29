import { Search } from "lucide-react";

export default function SearchBar({ value, onChange, onSubmit, disabled }) {
  const isEmpty = value.trim().length === 0;

  function handleSubmit(event) {
    event.preventDefault();
    if (isEmpty || disabled) return;
    onSubmit();
  }

  return (
    <form className="search-bar" onSubmit={handleSubmit} role="search">
      <label className="visually-hidden" htmlFor="guidely-question">
        Ask Guidely a question
      </label>
      <span className="search-bar-icon" aria-hidden="true">
        <Search size={18} />
      </span>
      <input
        id="guidely-question"
        className="search-input"
        type="text"
        autoComplete="off"
        placeholder="Ask Guidely anything..."
        value={value}
        disabled={disabled}
        onChange={(event) => onChange(event.target.value)}
      />
      <button type="submit" className="button primary" disabled={isEmpty || disabled}>
        {disabled ? "Searching..." : "Search"}
      </button>
    </form>
  );
}

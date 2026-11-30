import { Globe } from "lucide-react";

export default function LanguagePicker({ value, onChange }) {
  return (
    <label className="language-select">
      <Globe size={16} aria-hidden="true" />
      <select value={value} onChange={(event) => onChange(event.target.value)} aria-label="Speech language">
        <option value="en">English</option>
        <option value="hi">हिन्दी</option>
        <option value="kn">ಕನ್ನಡ</option>
      </select>
    </label>
  );
}

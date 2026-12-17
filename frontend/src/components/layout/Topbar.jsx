import { Search, Bell } from "lucide-react";

export default function Topbar({ activePage }) {
  return (
    <header className="topbar">
      <div>
        <span className="breadcrumb">Workspace / </span>
        <strong>{activePage}</strong>
      </div>
    </header>
  );
}

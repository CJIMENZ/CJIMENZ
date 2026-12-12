"use client";

import { useRef, useState } from "react";
import { flushSync } from "react-dom";
import { days, topics, findWorkshops, type Filters } from "../lib/workshops";

type Session = ReturnType<typeof findWorkshops>[number];

function Print({ id }: { id: string }) {
  return <span className={"print " + id} aria-hidden="true">
    {Array.from({length: 10}, (_, index) => <i key={index} />)}
  </span>;
}

export default function Page() {
  const [filters, setFilters] = useState<Filters>({});
  const [selected, setSelected] = useState<Session>();
  const search = useRef<HTMLInputElement>(null);
  const dialog = useRef<HTMLDialogElement>(null);
  const results = findWorkshops(filters);
  const clear = () => {
    setFilters({});
    search.current?.focus();
  };
  return <main>
    <header><span><b aria-hidden="true"><svg width="34" height="34" viewBox="0 0 32 32" stroke="currentColor" strokeWidth="4"><path d="M16 0v32M0 16h32M5 5l22 22M5 27L27 5"/></svg></b> Studio calendar</span><small>Sample program</small></header>
    <h1>Weekend <em>workshops</em></h1>
    <p className="intro">Spend a morning or afternoon making something by hand. Beginners welcome.</p>
    <section className="controls" aria-label="Filter workshops">
      <label className="search">
        <svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
          <circle cx="10" cy="10" r="7"/><path d="M15 15L22 22"/>
        </svg>
        <input ref={search} type="search" placeholder="Search" aria-label="Search workshops" value={filters.query ?? ""}
          maxLength={100} onChange={e => setFilters({...filters, query: e.target.value})}/>
      </label>
      <div className="days" role="group" aria-label="Workshop day">
        {([undefined, ...days] as const).map(day =>
          <button key={day ?? "all"} aria-pressed={filters.day === day}
            onClick={() => setFilters({...filters, day})}>{day ?? "Both days"}</button>)}
      </div>
      <select aria-label="Workshop topic" value={filters.topic ?? ""}
        onChange={e => setFilters({...filters, topic: topics.find(t => t === e.target.value)})}>
        <option value="">All topics</option>
        {topics.map(topic => <option key={topic}>{topic}</option>)}
      </select>
    </section>
    <div className="count">
      <span role="status">{results.length} workshop{results.length === 1 ? "" : "s"}</span>
      {(filters.query || filters.day || filters.topic) && <button onClick={clear}>Clear filters</button>}
    </div>
    <div className="grid">
      {results.map(item =>
        <button className="card" key={item.id} aria-haspopup="dialog" onClick={() => {
          flushSync(() => setSelected(item));
          dialog.current?.showModal();
        }}>
          <Print id={item.id}/>
          <span className="info">
            <small>{item.topic} · {item.minutes} min</small>
            <strong>{item.title}</strong>
            <span>{item.day} · {item.time}</span>
            <span className="arrow" aria-hidden="true"><svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" strokeWidth="1.7"><path d="M3 17L17 3M4 3h13v13"/></svg></span>
          </span>
        </button>)}
    </div>
    {!results.length && <section className="empty"><h2>No workshops found</h2>
      <p>Try a different word or clear the day and topic filters.</p>
      <button onClick={clear}>Show all workshops</button>
    </section>}
    <dialog ref={dialog} aria-labelledby="title">
      <form method="dialog"><button aria-label="Close details">×</button></form>
      {selected && <>
        <Print id={selected.id}/>
        <div className="details">
          <small>{selected.topic} · {selected.minutes} min</small>
          <h2 id="title">{selected.title}</h2>
          <b>{selected.day} · {selected.time}</b>
          <p>{selected.summary}</p>
          <h3>Before you come</h3>
          <p>{selected.bring}</p>
        </div>
      </>}
    </dialog>
  </main>;
}

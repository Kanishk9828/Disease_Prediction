// A figure whose parts light up for the areas with picked symptoms. The buttons beside it do the same job for keyboards and screen readers.
const PARTS = [
  ["Head and mind", <path d="M76 38a24 26 0 0 1 48 0z" />],
  ["Eyes, nose and throat", <path d="M76 42h48c0 14-7 24-14 28v14H90V70c-7-4-14-14-14-28z" />],
  ["Chest and breathing", <path d="M90 88h20c14 0 28 4 30 14l-5 54H65l-5-54c2-10 16-14 30-14z" />],
  ["Stomach and digestion", <path d="M65 160h70l-3 50H68z" />],
  ["Urine and periods", <path d="M68 214h64l6 34H62z" />],
  ["Muscles and joints", <path d="M56 100l-14 70-8 56h14l12-54 2-40zM144 100l14 70 8 56h-14l-12-54-2-40zM62 252h36l-4 80H70zM138 252h-36l4 80h24z" />],
  ["Legs and circulation", <path d="M70 336h24l-3 78H76zM130 336h-24l3 78h15z" />],
  ["Skin and nails", <path d="M33 230h15l1 18-6 10-8-3-4-12zM167 230h-15l-1 18 6 10 8-3 4-12zM75 418h16v14H64c0-7 5-11 11-14zM125 418h-16v14h27c0-7-5-11-11-14z" />],
];

export default function Body({ groups, selected, onPick }) {
  const count = (keys) => keys.filter((k) => selected.includes(k)).length;
  const counts = Object.fromEntries(groups.map(([name, keys]) => [name, count(keys)]));
  return (
    <nav className="body" aria-label="Body areas">
      <svg viewBox="20 6 160 432" aria-hidden="true" className={counts.General ? "general" : ""}>
        {PARTS.map(([name, shape]) => (
          <g key={name} className={counts[name] ? "on" : ""} onClick={() => onPick(name)}><title>{name}</title>{shape}</g>
        ))}
      </svg>
      <ul>
        {groups.map(([name]) => (
          <li key={name}>
            <button type="button" className={counts[name] ? "on" : ""} onClick={() => onPick(name)}>
              {name}{counts[name] > 0 && <span className="num" key={counts[name]}>{counts[name]}</span>}
            </button>
          </li>
        ))}
      </ul>
    </nav>
  );
}

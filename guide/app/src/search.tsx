import { Autocomplete } from "@base-ui/react/autocomplete";
import { Dialog } from "@base-ui/react/dialog";
import { Search } from "lucide-react";
import { useMemo, useRef, useState } from "react";
import { Chapter } from "./chapter";
import { cn } from "./cn";
import { Guide } from "./guide";
import { href } from "./route";

/** One thing search can find: a command, or a menu of them. */
type Hit = {
  readonly href: string;
  readonly chapter: string;
  readonly title: string;
  readonly detail: string;
  readonly where: string;
};

const everything: Hit[] = [
  ...Guide.recipes().map(({ skill, command }) => ({
    href: href.recipe(skill.name, command.name),
    chapter: skill.name,
    title: command.name,
    detail: command.purpose.replaceAll("`", ""),
    where: Chapter.of(skill.name).title,
  })),
  ...Guide.data.menus.map((m) => ({
    href: href.menus(m.id),
    chapter: "menus",
    title: m.title,
    detail: m.steps.map((s) => s.command).join(", "),
    where: "Menu",
  })),
];

/** Name matches first, then words in the purpose; ties keep book order. */
function find(query: string): Hit[] {
  const words = query.toLowerCase().split(/\s+/).filter(Boolean);
  if (words.length === 0) return everything;
  const scored: { hit: Hit; score: number; order: number }[] = [];
  everything.forEach((hit, order) => {
    const title = hit.title.toLowerCase();
    const text = `${title} ${hit.detail.toLowerCase()} ${hit.where.toLowerCase()}`;
    if (!words.every((w) => text.includes(w))) return;
    const [first = ""] = words;
    const score = title === first ? 0 : title.startsWith(first) ? 1 : title.includes(first) ? 2 : 3;
    scored.push({ hit, score, order });
  });
  return scored.sort((a, b) => a.score - b.score || a.order - b.order).map((s) => s.hit);
}

export function SearchDialog({ open, onOpenChange }: { open: boolean; onOpenChange: (open: boolean) => void }) {
  const [query, setQuery] = useState("");
  const input = useRef<HTMLInputElement>(null);
  const highlighted = useRef<Hit | undefined>(undefined);
  const results = useMemo(() => find(query), [query]);

  function go(target: string) {
    onOpenChange(false);
    setQuery("");
    window.location.hash = target;
  }

  return (
    <Dialog.Root
      open={open}
      onOpenChange={(next) => {
        onOpenChange(next);
        if (!next) setQuery("");
      }}
    >
      <Dialog.Portal>
        <Dialog.Backdrop className="fixed inset-0 z-30 bg-(--scrim) transition-opacity duration-150 ease-out data-[ending-style]:opacity-0 data-[starting-style]:opacity-0" />
        <Dialog.Popup
          initialFocus={input}
          className="fixed top-[10vh] left-1/2 z-30 flex max-h-[76vh] w-[min(42rem,calc(100vw-2rem))] -translate-x-1/2 flex-col overflow-hidden rounded-xl border border-rule bg-card shadow-[0_2px_6px_rgb(var(--shade)/0.08),0_24px_64px_-16px_rgb(var(--shade)/0.4)] transition-[opacity,scale] duration-150 ease-out data-[ending-style]:scale-[0.98] data-[ending-style]:opacity-0 data-[starting-style]:scale-[0.98] data-[starting-style]:opacity-0"
        >
          <Dialog.Title className="sr-only">Search commands and menus</Dialog.Title>
          <Autocomplete.Root
            items={results}
            filter={null}
            inline
            open
            autoHighlight="always"
            keepHighlight
            value={query}
            itemToStringValue={(hit: Hit) => hit.title}
            onItemHighlighted={(hit: Hit | undefined) => {
              highlighted.current = hit;
            }}
            onValueChange={(value, details) => {
              // Picking an item navigates (below); only typing changes the query.
              if (details.reason !== "item-press") setQuery(value);
            }}
            onOpenChange={(next, details) => {
              if (!next && details.reason === "escape-key") onOpenChange(false);
            }}
          >
            <label className="flex items-center gap-3 border-b border-rule px-5">
              <Search className="size-5 shrink-0 text-muted" aria-hidden="true" />
              <Autocomplete.Input
                ref={input}
                onKeyDown={(e) => {
                  // An inline list has no popup to commit into, so Enter opens the highlighted hit itself.
                  if (e.key === "Enter" && highlighted.current) {
                    e.preventDefault();
                    go(highlighted.current.href);
                  }
                }}
                aria-label="Search commands and menus"
                placeholder="Search by what you want to change: spacing, toast, drag"
                className="h-14 min-w-0 flex-1 bg-transparent text-[1.125rem] text-ink outline-none placeholder:text-muted"
              />
            </label>
            <Autocomplete.Empty className="px-6 py-8 text-ink-2 empty:hidden">
              No command or menu matches “{query.trim()}”. Try a word for what you want to change, such as spacing,
              colour or loading.
            </Autocomplete.Empty>
            <Autocomplete.List className="min-h-0 flex-1 overflow-y-auto overscroll-contain p-2 empty:hidden">
              {(hit: Hit) => (
                <Autocomplete.Item
                  key={hit.href}
                  value={hit}
                  onClick={() => go(hit.href)}
                  className="grid cursor-default grid-cols-[minmax(0,11rem)_1fr] items-baseline gap-x-5 rounded-lg px-3 py-2.5 data-[highlighted]:bg-well"
                >
                  <span className={cn("truncate text-ink", hit.chapter === "menus" ? "font-medium" : "font-mono text-[0.9375rem]")}>
                    {hit.title}
                  </span>
                  <span className="line-clamp-2 text-[0.875rem] leading-snug text-ink-2">
                    <span className="text-muted in-data-highlighted:text-ink-2">{hit.where}. </span>
                    {hit.detail}
                  </span>
                </Autocomplete.Item>
              )}
            </Autocomplete.List>
          </Autocomplete.Root>
          <p className="border-t border-rule px-5 py-2.5 text-[0.875rem] text-muted">
            Arrow keys to move, Enter to open, Esc to close.
          </p>
        </Dialog.Popup>
      </Dialog.Portal>
    </Dialog.Root>
  );
}

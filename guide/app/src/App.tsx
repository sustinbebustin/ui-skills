import { useEffect, useMemo, useRef, useState } from "react";
import { Chapter } from "./chapter";
import { Header, NavDrawer, Sidebar } from "./frame";
import { Home, MenuPage, MenusPage, Missing, RecipePage, SkillPage } from "./pages";
import { Route, useHash } from "./route";
import { SearchDialog } from "./search";

const NAME = "ui command guide";

function titleOf(route: Route): string {
  switch (route.kind) {
    case "home":
      return NAME;
    case "skill":
      return `${Chapter.of(route.skill.name).title} · ${NAME}`;
    case "recipe":
      return `${route.recipe.command.name} · ${Chapter.of(route.recipe.skill.name).title} · ${NAME}`;
    case "menus":
      return `Menus · ${NAME}`;
    case "menu":
      return `${route.menu.title} · ${NAME}`;
    case "missing":
      return `Not found · ${NAME}`;
  }
}

function PageFor({ route }: { route: Route }) {
  switch (route.kind) {
    case "home":
      return <Home />;
    case "skill":
      return <SkillPage skill={route.skill} />;
    case "recipe":
      return <RecipePage recipe={route.recipe} />;
    case "menus":
      return <MenusPage />;
    case "menu":
      return <MenuPage menu={route.menu} />;
    case "missing":
      return <Missing hash={route.hash} />;
  }
}

function typingInto(target: EventTarget | null): boolean {
  return target instanceof HTMLElement && (target.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(target.tagName));
}

export function App() {
  const hash = useHash();
  const route = useMemo(() => Route.parse(hash), [hash]);
  const [searching, setSearching] = useState(false);
  const [navOpen, setNavOpen] = useState(false);
  const main = useRef<HTMLElement>(null);
  const firstPage = useRef(true);

  // Each hash is a new page: set its title, land the reader at its top and move focus to its heading, except on the
  // first page, where focus stays where the browser put it.
  useEffect(() => {
    document.title = titleOf(route);
    window.scrollTo(0, 0);
    if (firstPage.current) {
      firstPage.current = false;
      return;
    }
    main.current?.querySelector<HTMLElement>("[data-page-title]")?.focus({ preventScroll: true });
  }, [route]);

  useEffect(() => {
    function onKey(e: KeyboardEvent) {
      if (e.key === "/" && !e.metaKey && !e.ctrlKey && !e.altKey && !typingInto(e.target)) {
        e.preventDefault();
        setSearching(true);
      }
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  return (
    <>
      <button
        type="button"
        onClick={() => main.current?.querySelector<HTMLElement>("[data-page-title]")?.focus()}
        className="sr-only z-40 rounded-md bg-ink px-4 py-2 text-card focus:not-sr-only focus:fixed focus:top-3 focus:left-3"
      >
        Skip to the page
      </button>
      <Header route={route} onSearch={() => setSearching(true)} onMenu={() => setNavOpen(true)} />
      <div className="flex">
        <Sidebar route={route} />
        <main ref={main} className="min-w-0 flex-1">
          <PageFor route={route} />
        </main>
      </div>
      <NavDrawer route={route} open={navOpen} onOpenChange={setNavOpen} />
      <SearchDialog open={searching} onOpenChange={setSearching} />
    </>
  );
}

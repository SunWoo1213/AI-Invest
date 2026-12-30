import { create } from "zustand";

const STORAGE_KEY = "theme";
const darkQuery = window.matchMedia("(prefers-color-scheme: dark)");

const readChoice = () => {
  try {
    const stored = localStorage.getItem(STORAGE_KEY);
    return stored === "light" || stored === "dark" ? stored : "system";
  } catch {
    return "system";
  }
};

const storeChoice = (choice) => {
  try {
    if (choice === "system") {
      localStorage.removeItem(STORAGE_KEY);
    } else {
      localStorage.setItem(STORAGE_KEY, choice);
    }
    return true;
  } catch {
    return false;
  }
};

const resolveTheme = (choice) => {
  if (choice !== "system") return choice;
  return darkQuery.matches ? "dark" : "light";
};

const applyChoice = (choice) => {
  if (choice === "system") {
    document.documentElement.removeAttribute("data-theme");
  } else {
    document.documentElement.setAttribute("data-theme", choice);
  }
};

const initialChoice = readChoice();

const useThemeStore = create((set) => ({
  choice: initialChoice,
  resolved: resolveTheme(initialChoice),
  setChoice: (choice) => {
    storeChoice(choice);
    applyChoice(choice);
    set({ choice, resolved: resolveTheme(choice) });
  },
}));

applyChoice(initialChoice);

window.addEventListener("storage", (event) => {
  if (event.key !== null && event.key !== STORAGE_KEY) return;
  const choice = readChoice();
  applyChoice(choice);
  useThemeStore.setState({ choice, resolved: resolveTheme(choice) });
});

darkQuery.addEventListener("change", () => {
  const { choice } = useThemeStore.getState();
  if (choice === "system") {
    useThemeStore.setState({ resolved: resolveTheme(choice) });
  }
});

export const supportsThemeSwitch =
  typeof CSS !== "undefined" && CSS.supports("color", "light-dark(black, white)");

export default useThemeStore;

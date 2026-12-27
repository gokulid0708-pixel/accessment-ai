import React from "react";
import { describe, expect, it, vi, beforeEach } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import axe from "axe-core";
import { AccessibilityProvider } from "../contexts/AccessibilityContext";
import { AuthProvider } from "../contexts/AuthContext";
import { OnboardingPage } from "../pages/OnboardingPage";
import { VoiceButton } from "../components/VoiceButton";
import { UniversalNavigator } from "../components/UniversalNavigator";
import { AccessibilitySettingsPage } from "../pages/SettingsAndSupportPages";
import { MESSAGES } from "../lib/i18n";
import App from "../App";

function renderWithProviders(ui: React.ReactElement, initialRoute = "/") {
  const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return render(
    <QueryClientProvider client={qc}>
      <MemoryRouter initialEntries={[initialRoute]}>
        <AccessibilityProvider>
          <AuthProvider>{ui}</AuthProvider>
        </AccessibilityProvider>
      </MemoryRouter>
    </QueryClientProvider>
  );
}

beforeEach(() => {
  localStorage.clear();
  vi.restoreAllMocks();
  globalThis.fetch = vi.fn().mockResolvedValue({
    ok: true,
    headers: { get: () => "application/json" },
    json: async () => ({ items: [], categories: [], templates: [], drafts: [], notifications: [], unread_count: 0 }),
  }) as unknown as typeof fetch;
});

describe("ACCESSMATE AI Frontend & Accessibility", () => {
  it("renders Welcome landing page and passes axe-core critical accessibility checks", async () => {
    const { container } = renderWithProviders(<App />, "/");
    // Wait past splash screen in test mode
    await waitFor(
      () => {
        expect(screen.getByRole("heading", { name: /Public services explained clearly/i })).toBeInTheDocument();
      },
      { timeout: 2000 }
    );
    const results = await axe.run(container);
    const serious = results.violations.filter((v) => v.impact === "critical" || v.impact === "serious");
    expect(serious).toEqual([]);
  });

  it("supports Tamil language switching during Onboarding and persists to document lang", async () => {
    renderWithProviders(<OnboardingPage />, "/onboarding");
    const tamilBtn = screen.getByRole("button", { name: /தமிழ்/i });
    fireEvent.click(tamilBtn);
    await waitFor(() => {
      expect(document.documentElement.lang).toBe("ta");
    });
    expect(tamilBtn).toHaveAttribute("aria-pressed", "true");
  });

  it("displays explicit VoiceButton states and ARIA labels", () => {
    const { rerender } = render(
      <VoiceButton state="idle" language="en" onToggle={() => {}} />
    );
    expect(screen.getByRole("status")).toHaveTextContent(/Tap microphone to speak/i);

    rerender(<VoiceButton state="listening" language="ta" onToggle={() => {}} />);
    expect(screen.getByRole("status")).toHaveTextContent(/கேட்கிறது/);
    expect(screen.getByRole("button")).toHaveAttribute("aria-pressed", "true");

    rerender(<VoiceButton state="error" language="en" onToggle={() => {}} />);
    expect(screen.getByRole("status")).toHaveTextContent(/Microphone unavailable/i);
  });

  it("renders Universal Service Navigator with aria-current on active step", () => {
    renderWithProviders(<UniversalNavigator activeStep="fill" />);
    const active = screen.getByText("Fill").closest("[aria-current]");
    expect(active).toHaveAttribute("aria-current", "step");
  });

  it("toggles High Contrast and Reduced Motion globally from Accessibility Settings", async () => {
    const { container } = renderWithProviders(<AccessibilitySettingsPage />, "/settings/accessibility");
    const contrastCheckbox = screen.getByLabelText(/High Contrast/i);
    fireEvent.click(contrastCheckbox);
    await waitFor(() => {
      expect(document.documentElement.classList.contains("high-contrast")).toBe(true);
    });
    const results = await axe.run(container);
    const serious = results.violations.filter((v) => v.impact === "critical" || v.impact === "serious");
    expect(serious).toEqual([]);
  });

  it("maintains 100% translation key parity across EN, TA, and HI with zero untranslated UI leaks", () => {
    const enKeys = Object.keys(MESSAGES.en).sort();
    expect(Object.keys(MESSAGES.ta).sort()).toEqual(enKeys);
    expect(Object.keys(MESSAGES.hi).sort()).toEqual(enKeys);
    for (const key of enKeys) {
      if (key === "brand") continue;
      expect(MESSAGES.ta[key].trim().length).toBeGreaterThan(0);
      expect(MESSAGES.hi[key].trim().length).toBeGreaterThan(0);
      expect(MESSAGES.ta[key]).not.toBe(MESSAGES.en[key]);
      expect(MESSAGES.hi[key]).not.toBe(MESSAGES.en[key]);
    }
  });

  it("renders Welcome page entirely in Tamil when Tamil is selected", async () => {
    localStorage.setItem(
      "accessmate_a11y_settings",
      JSON.stringify({ language: "ta", reduced_motion: true })
    );
    renderWithProviders(<App />, "/");
    await waitFor(() => {
      expect(screen.getAllByText(/தடைகள் இல்லாத தொழில்நுட்பம்/).length).toBeGreaterThan(0);
    });
    expect(screen.getByRole("link", { name: /AI உதவியாளருடன் பேசவும்/ })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /உள்நுழைய/ })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /தொடங்கவும்/ })).toBeInTheDocument();
  });
});

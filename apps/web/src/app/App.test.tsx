import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { App } from "./App";

const okHealth = {
  status: "ok",
  service: "risetkit-api",
  version: "0.1.0",
  environment: "test",
  database: "ok",
  request_id: null,
};

function mockFetch() {
  vi.stubGlobal(
    "fetch",
    vi.fn().mockImplementation((url: string) => {
      if (url.includes("/api/v1/health")) {
        return Promise.resolve({ ok: true, json: async () => okHealth });
      }
      if (url.includes("/api/v1/projects")) {
        return Promise.resolve({ ok: true, json: async () => [] });
      }
      if (url.includes("/api/v1/provider")) {
        return Promise.resolve({
          ok: true,
          json: async () => ({
            configured: false,
            provider: "openai-compatible",
            model: "",
            base_url: null,
            timeout_seconds: 30,
          }),
        });
      }
      return Promise.resolve({ ok: false, status: 404, json: async () => ({}) });
    }),
  );
}

describe("RisetKit shell", () => {
  beforeEach(mockFetch);

  it("renders navigation and the English welcome state", async () => {
    render(<App />);
    expect(
      screen.getByRole("navigation").querySelector("button")?.textContent,
    ).toBe("Projects");
    expect(
      screen.getAllByRole("button", { name: "Literature Matrix" })[0],
    ).toBeInTheDocument();
    expect(
      screen.getByRole("heading", { name: "Your research workspace" }),
    ).toBeInTheDocument();
    await waitFor(() => {
      expect(
        screen.getByText("No projects yet. Create one to get started."),
      ).toBeInTheDocument();
    });
    await waitFor(() => {
      expect(screen.getByRole("status")).toHaveTextContent("API connected");
    });
  });

  it("switches UI strings to Indonesian", async () => {
    render(<App />);
    fireEvent.change(screen.getByLabelText("Language"), {
      target: { value: "id" },
    });
    expect(
      screen.getByRole("navigation").querySelector("button")?.textContent,
    ).toBe("Proyek");
    expect(
      screen.getByRole("heading", { name: "Ruang kerja riset Anda" }),
    ).toBeInTheDocument();
    await waitFor(() => {
      expect(
        screen.getByText("Belum ada proyek. Buat satu untuk mulai."),
      ).toBeInTheDocument();
    });
    await waitFor(() => {
      expect(screen.getByRole("status")).toHaveTextContent("API terhubung");
    });
  });

  it("shows checking state before health resolves", () => {
    vi.stubGlobal("fetch", vi.fn().mockReturnValue(new Promise(() => {})));
    render(<App />);
    expect(screen.getByRole("status")).toHaveTextContent("Checking API");
  });
});

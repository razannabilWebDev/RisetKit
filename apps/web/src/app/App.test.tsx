import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { App } from "./App";

const okResponse = {
  status: "ok",
  service: "risetkit-api",
  version: "0.1.0",
  environment: "test",
  database: "ok",
  request_id: null,
};

describe("RisetKit shell", () => {
  beforeEach(() => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        json: async () => okResponse,
      }),
    );
  });

  it("renders navigation and the English welcome state", async () => {
    render(<App />);
    expect(screen.getByText("Projects")).toBeInTheDocument();
    expect(screen.getByText("Literature Matrix")).toBeInTheDocument();
    expect(
      screen.getByRole("heading", { name: "Your research workspace" }),
    ).toBeInTheDocument();
    await waitFor(() => {
      expect(screen.getByRole("status")).toHaveTextContent("API connected");
    });
  });

  it("switches UI strings to Indonesian", async () => {
    render(<App />);
    fireEvent.change(screen.getByLabelText("Language"), {
      target: { value: "id" },
    });
    expect(screen.getByText("Proyek")).toBeInTheDocument();
    expect(
      screen.getByRole("heading", { name: "Ruang kerja riset Anda" }),
    ).toBeInTheDocument();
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

import { fireEvent, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, expect, test, vi } from "vitest";
import AdminPage from "../src/AdminPage.jsx";
import App from "../src/App.jsx";

const EVENT = {
  id: 1, code: "ROCK", name: "Rock Night", venue: "City Hall", category: "concert",
  starts_at: "2099-01-01T10:00:00Z", price: 499, seats_available: 10,
};
let fetchMock;

beforeEach(() => {
  localStorage.clear();
  fetchMock = vi.fn(async (url, options) =>
    new Response(JSON.stringify(options.method === "GET" ? [EVENT] : EVENT)));
  vi.stubGlobal("fetch", fetchMock);
  vi.stubGlobal("confirm", () => true);
});

/** The first non-GET request: its method, URL and body. */
function sent() {
  const [url, { method, body }] = fetchMock.mock.calls.find(([, o]) => o.method !== "GET");
  return { method, url, body: body && JSON.parse(body) };
}

test("creates an event with numbers and a UTC time", async () => {
  render(<AdminPage token="abc" />);
  const fill = (label, value) => fireEvent.change(screen.getByLabelText(label), { target: { value } });
  fill("Code", "TECH");
  fill("Event name", "Tech Summit");
  fill("Venue", "Expo");
  fill("Category", "conference");
  fill("Starts at", "2099-05-01T10:00");
  fill("Price", "1500");
  fill("Seats", "200");

  await userEvent.click(screen.getByRole("button", { name: "Create event" }));

  expect(sent().method).toBe("POST");
  expect(sent().body).toMatchObject({ code: "TECH", price: 1500, seats_available: 200 });
  expect(sent().body.starts_at).toBe(new Date("2099-05-01T10:00").toISOString());
});

test("updates an event", async () => {
  render(<AdminPage token="abc" />);
  await userEvent.click(await screen.findByRole("button", { name: "Edit Rock Night" }));
  fireEvent.change(screen.getByLabelText("Event name"), { target: { value: "New Name" } });

  await userEvent.click(screen.getByRole("button", { name: "Save changes" }));

  expect(sent().method).toBe("PUT");
  expect(sent().url).toMatch(/\/api\/events\/1$/);
  expect(sent().body.name).toBe("New Name");
});

test("deletes an event", async () => {
  render(<AdminPage token="abc" />);

  await userEvent.click(await screen.findByRole("button", { name: "Delete Rock Night" }));

  expect(sent().method).toBe("DELETE");
});

test("adds seats", async () => {
  render(<AdminPage token="abc" />);
  await userEvent.type(await screen.findByLabelText("New seats for Rock Night"), "5");

  await userEvent.click(screen.getByRole("button", { name: "Add seats to Rock Night" }));

  expect(sent().url).toContain("/api/events/1/add-seats");
  expect(sent().body).toEqual({ seats: 5 });
});

test.each([["admin", 1], ["user", 0]])("%s sees %i Admin tab", (role, count) => {
  localStorage.setItem("token", `x.${btoa(JSON.stringify({ role }))}.y`);

  render(<App />);

  expect(screen.queryAllByRole("button", { name: "Admin" })).toHaveLength(count);
});

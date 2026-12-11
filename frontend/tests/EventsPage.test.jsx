import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, expect, test, vi } from "vitest";
import EventsPage from "../src/EventsPage.jsx";

const event = (id, name, changes = {}) => ({
  id, name, code: `E${id}`, venue: "City Hall", category: "concert",
  starts_at: "2099-01-01T10:00:00Z", price: 499, seats_available: 10, ...changes,
});
const EVENTS = [
  event(1, "Rock Night"),
  event(2, "Sold Show", { seats_available: 0 }),
  event(3, "Old Show", { starts_at: "2000-01-01T10:00:00Z" }),
];
let fetchMock;

beforeEach(() => {
  fetchMock = vi.fn(async (url, options) =>
    new Response(JSON.stringify(options.method === "POST" ? { id: 9 } : EVENTS)));
  vi.stubGlobal("fetch", fetchMock);
});

test("lists events", async () => {
  render(<EventsPage token="abc" />);

  expect(await screen.findByText("Rock Night")).toBeInTheDocument();
});

test("disables booking for sold out and started events", async () => {
  render(<EventsPage token="abc" />);

  expect(await screen.findByRole("button", { name: "Book Rock Night" })).toBeEnabled();
  expect(screen.getByRole("button", { name: "Book Sold Show" })).toBeDisabled();
  expect(screen.getByRole("button", { name: "Book Old Show" })).toBeDisabled();
});

test("books the chosen number of tickets", async () => {
  render(<EventsPage token="abc" />);
  const tickets = await screen.findByLabelText("Tickets for Rock Night");

  await userEvent.clear(tickets);
  await userEvent.type(tickets, "2");
  await userEvent.click(screen.getByRole("button", { name: "Book Rock Night" }));

  const [url, options] = fetchMock.mock.calls.find(([, o]) => o.method === "POST");
  expect(url).toContain("/api/events/1/book");
  expect(JSON.parse(options.body)).toEqual({ tickets: 2 });
  expect(await screen.findByRole("status")).toHaveTextContent("Booked");
});

test("searches using only the filled filters", async () => {
  render(<EventsPage token="abc" />);

  await userEvent.type(screen.getByLabelText("Name"), "rock");
  await userEvent.click(screen.getByRole("button", { name: "Search" }));

  expect(fetchMock.mock.lastCall[0]).toMatch(/\/api\/events\/search\?name=rock$/);
});

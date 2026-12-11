import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, expect, test, vi } from "vitest";
import BookingsPage from "../src/BookingsPage.jsx";

const booking = (id, name, changes = {}) => ({
  id, event_name: name, event_starts_at: "2099-01-01T10:00:00Z",
  tickets: 2, total_price: 998, status: "confirmed", ...changes,
});
const BOOKINGS = [
  booking(1, "Rock Night"),
  booking(2, "Cancelled Show", { status: "cancelled" }),
  booking(3, "Old Show", { event_starts_at: "2000-01-01T10:00:00Z" }),
];
let fetchMock;

beforeEach(() => {
  fetchMock = vi.fn(async () => new Response(JSON.stringify(BOOKINGS)));
  vi.stubGlobal("fetch", fetchMock);
});

test("lists the user's bookings", async () => {
  render(<BookingsPage token="abc" />);

  expect(await screen.findByText("Rock Night")).toBeInTheDocument();
  expect(screen.getByText("Cancelled Show")).toBeInTheDocument();
  expect(fetchMock.mock.calls[0][0]).toContain("/api/bookings/me");
});

test("offers cancel only for bookings that can still be cancelled", async () => {
  render(<BookingsPage token="abc" />);

  await screen.findByText("Rock Night");

  const buttons = screen.getAllByRole("button", { name: /^Cancel/ });
  expect(buttons).toHaveLength(1);
  expect(buttons[0]).toHaveAccessibleName("Cancel Rock Night");
});

test("cancels a booking", async () => {
  render(<BookingsPage token="abc" />);

  await userEvent.click(await screen.findByRole("button", { name: "Cancel Rock Night" }));

  const [url] = fetchMock.mock.calls.find(([, options]) => options.method === "POST");
  expect(url).toContain("/api/bookings/1/cancel");
});

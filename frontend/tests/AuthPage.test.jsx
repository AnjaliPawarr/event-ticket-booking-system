import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, test, vi } from "vitest";
import AuthPage from "../src/AuthPage.jsx";

const reply = (status, body) => new Response(JSON.stringify(body), { status });

async function submit(buttonName) {
  const user = userEvent.setup();
  await user.type(screen.getByLabelText("Email"), "anu@example.com");
  await user.type(screen.getByLabelText("Password"), "secret123");
  await user.click(screen.getByRole("button", { name: buttonName }));
}

test("logs in and hands the token to the app", async () => {
  vi.stubGlobal("fetch", vi.fn().mockResolvedValue(reply(200, { access_token: "abc" })));
  const onLogin = vi.fn();
  render(<AuthPage onLogin={onLogin} />);

  await submit("Log in");

  expect(onLogin).toHaveBeenCalledWith("abc");
});

test("shows the error sent by the server", async () => {
  vi.stubGlobal("fetch", vi.fn().mockResolvedValue(reply(401, { detail: "Invalid email or password" })));
  render(<AuthPage onLogin={vi.fn()} />);

  await submit("Log in");

  expect(await screen.findByRole("alert")).toHaveTextContent("Invalid email or password");
});

test("registers and then logs in", async () => {
  const fetchMock = vi
    .fn()
    .mockResolvedValueOnce(reply(201, { id: 1 }))
    .mockResolvedValueOnce(reply(200, { access_token: "abc" }));
  vi.stubGlobal("fetch", fetchMock);
  const onLogin = vi.fn();
  render(<AuthPage onLogin={onLogin} />);

  await userEvent.click(screen.getByRole("button", { name: "Create an account" }));
  await submit("Register");

  expect(fetchMock.mock.calls[0][0]).toContain("/api/auth/register");
  expect(onLogin).toHaveBeenCalledWith("abc");
});

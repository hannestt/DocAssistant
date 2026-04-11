import { auth } from "@/lib/auth";
import { NextResponse } from "next/server";

const PROTECTED = ["/docassistant", "/dashboard"];

export default auth((req) => {
  const isProtected = PROTECTED.some((path) =>
    req.nextUrl.pathname.startsWith(path)
  );

  if (isProtected && !req.auth) {
    const signIn = new URL("/auth/signin", req.url);
    signIn.searchParams.set("callbackUrl", req.nextUrl.pathname);
    return NextResponse.redirect(signIn);
  }

  return NextResponse.next();
});

export const config = {
  matcher: ["/((?!api|_next/static|_next/image|favicon.ico).*)"],
};

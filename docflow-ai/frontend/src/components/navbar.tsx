"use client";

import Link from "next/link";
import { useAuth } from "@/lib/auth-context";

export function Navbar() {
  const { user, logout } = useAuth();

  return (
    <nav className="border-b border-gray-200 bg-white">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3">
        <div className="flex items-center gap-8">
          <Link href="/dashboard" className="text-xl font-bold text-gray-900">
            DocFlow AI
          </Link>
          <div className="flex gap-4">
            <Link href="/dashboard" className="text-sm text-gray-600 hover:text-gray-900">
              Dashboard
            </Link>
            <Link href="/documents" className="text-sm text-gray-600 hover:text-gray-900">
              Documents
            </Link>
          </div>
        </div>
        {user && (
          <div className="flex items-center gap-4">
            <span className="text-sm text-gray-500">
              {user.full_name}{" "}
              <span className="rounded-full bg-blue-100 px-2 py-0.5 text-xs text-blue-700">
                {user.role}
              </span>
            </span>
            <button
              onClick={logout}
              className="text-sm text-gray-500 hover:text-gray-700"
            >
              Sign out
            </button>
          </div>
        )}
      </div>
    </nav>
  );
}

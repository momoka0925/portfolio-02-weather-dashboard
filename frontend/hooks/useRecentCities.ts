"use client";

import { useCallback, useEffect, useState } from "react";

const STORAGE_KEY = "recent-cities";
const MAX_ITEMS = 5;

// 最近検索した都市を localStorage に保存する。DB不要でUXを改善する。
export function useRecentCities() {
  const [cities, setCities] = useState<string[]>([]);

  useEffect(() => {
    // localStorageはSSRでは使えないため、マウント後に読み込む正当なパターン。
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      // eslint-disable-next-line react-hooks/set-state-in-effect
      if (raw) setCities(JSON.parse(raw) as string[]);
    } catch {
      // 破損データは無視して空のまま扱う
    }
  }, []);

  const add = useCallback((city: string) => {
    const name = city.trim();
    if (!name) return;
    setCities((prev) => {
      // 重複を除いて先頭に追加し、最大件数で切る（大文字小文字は区別せず重複判定）
      const deduped = prev.filter((c) => c.toLowerCase() !== name.toLowerCase());
      const next = [name, ...deduped].slice(0, MAX_ITEMS);
      localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
      return next;
    });
  }, []);

  return { cities, add };
}

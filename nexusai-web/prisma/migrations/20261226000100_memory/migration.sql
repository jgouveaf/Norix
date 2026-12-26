CREATE TABLE "Memory" (
  "id" TEXT NOT NULL PRIMARY KEY,
  "userId" TEXT NOT NULL REFERENCES "User"("id") ON DELETE CASCADE ON UPDATE CASCADE,
  "key" TEXT NOT NULL,
  "content" TEXT NOT NULL,
  "updatedAt" DATETIME NOT NULL
);
CREATE UNIQUE INDEX "Memory_userId_key_key" ON "Memory"("userId", "key");
CREATE INDEX "Memory_userId_updatedAt_idx" ON "Memory"("userId", "updatedAt");

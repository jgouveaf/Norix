ALTER TABLE "Message" ADD COLUMN "replyToRequestId" TEXT;
CREATE TABLE "Feedback" (
  "messageId" TEXT NOT NULL PRIMARY KEY,
  "status" TEXT NOT NULL CHECK ("status" IN ('pass','adjust','fail')),
  "criterion" TEXT NOT NULL DEFAULT '',
  "updatedAt" DATETIME NOT NULL,
  FOREIGN KEY ("messageId") REFERENCES "Message" ("id") ON DELETE CASCADE ON UPDATE CASCADE
);

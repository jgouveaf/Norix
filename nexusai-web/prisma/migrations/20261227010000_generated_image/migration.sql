CREATE TABLE "GeneratedImage" (
    "messageId" TEXT NOT NULL PRIMARY KEY,
    "png" BLOB NOT NULL,
    CONSTRAINT "GeneratedImage_messageId_fkey" FOREIGN KEY ("messageId") REFERENCES "Message" ("id") ON DELETE CASCADE ON UPDATE CASCADE
);

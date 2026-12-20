# Database Design

SQLite, one file (`heritage.db`), defined in `database/schema.sql`.

| Table | Holds | Links to |
|---|---|---|
| places | historical places | categories, periods |
| events | timeline events | periods |
| oral_histories | stories and accounts | categories, periods |
| images | picture details and licences | places |
| sources | title, publisher, URL, access date | none |
| record_sources | which source supports which claim | sources, places, events, oral_histories |
| categories, periods | lists used by the above | none |
| imported_photos | downloaded photos already added | none |

```
categories 1--* places *--1 periods 1--* events
categories 1--* oral_histories *--1 periods
places 1--* images
sources 1--* record_sources *--1 places / events / oral_histories
```

Every table with an `id` uses it as the primary key. Deleting a record also deletes its source links.
Deleting a category, period or place only empties the field that pointed to it.

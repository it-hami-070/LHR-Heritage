"""Describes every editable record type ONCE. The forms on screen, the
validation and the saving code are all generated from these descriptions."""


def field(name, label, kind="text", required=False, max_length=200, options=None, ref=None):
    return {"name": name, "label": label, "kind": kind, "required": required,
            "max": max_length, "options": options, "ref": ref}


def long(name, label, required=False):
    return field(name, label, "textarea", required, 5000)


PERIOD = field("period_id", "Historical period", "ref", ref="periods")
CATEGORY = field("category_id", "Category", "ref", ref="categories")

ENTITIES = {
    "places": {"table": "places", "label": "Historical places", "title": "name", "fields": [
        field("name", "Place name", required=True), CATEGORY, PERIOD,
        field("construction_date", "Construction date or period"), field("location", "Location"),
        long("introduction", "Introduction", True), long("background", "Historical background"),
        long("architecture", "Architecture"), long("significance", "Cultural significance"),
        long("facts", "Interesting facts (one per line)"), long("notes", "Uncertain or disputed points")]},
    "stories": {"table": "oral_histories", "label": "Oral histories", "title": "title", "fields": [
        field("title", "Story title", required=True), field("narrator", "Narrator (only if public or with consent)"),
        field("kind", "Type of record", "select", True, options=[
            "First-person account (summarised)", "First-hand interview (recorded by me)",
            "Researched historical narrative"]),
        CATEGORY, PERIOD, long("story", "Story or transcript", True),
        field("publication", "Publication or interview source", required=True, max_length=400),
        field("recorded_date", "Recording date"), field("location", "Related location"),
        field("media_reference", "Photograph or audio reference")]},
    "events": {"table": "events", "label": "Timeline events", "title": "title", "fields": [
        field("title", "Event title", required=True), PERIOD,
        field("date_label", "Date as displayed", required=True),
        field("sort_year", "Year used for ordering", "number", True),
        field("certainty", "Certainty", "select", True, options=["Documented", "Approximate", "Disputed"]),
        long("description", "Description", True)]},
    "images": {"table": "images", "label": "Images", "title": "title", "fields": [
        field("title", "Image title", required=True),
        field("filename", "Image file (JPG or PNG)", "image", True),
        field("gallery_section", "Gallery section", "select", True, options=[
            "Landmarks", "Architecture", "Old Lahore Streets", "Cultural Heritage",
            "Artefacts", "Archival Photographs"]),
        long("description", "Description"), field("source_url", "Original source URL", "url", max_length=600),
        field("author", "Photographer or institution"),
        field("licence", "Licence or permission", required=True),
        field("place_id", "Related place", "ref", ref="places")]},
    "sources": {"table": "sources", "label": "Sources", "title": "title", "fields": [
        field("title", "Source title", required=True, max_length=300),
        field("publisher", "Institution or publisher", required=True),
        field("url", "Original URL", "url", True, 600), field("access_date", "Access date", "date")]},
    "links": {"table": "record_sources", "label": "Source links (claims)", "title": "claim", "fields": [
        field("source_id", "Source", "ref", True, ref="sources"),
        field("place_id", "Supports place", "ref", ref="places"),
        field("story_id", "Supports oral history", "ref", ref="stories"),
        field("event_id", "Supports timeline event", "ref", ref="events"),
        long("claim", "Claim supported by this source", True)]},
    "categories": {"table": "categories", "label": "Categories", "title": "name", "fields": [
        field("name", "Category name", required=True, max_length=60)]},
    "periods": {"table": "periods", "label": "Historical periods", "title": "name", "fields": [
        field("name", "Period name", required=True, max_length=80), field("date_range", "Date range"),
        field("sort_order", "Display order", "number", True)]},
}

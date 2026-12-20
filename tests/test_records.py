import io

from tests.helpers import HEADERS, AppTestCase

STORY = {"title": "Test story", "kind": "Researched historical narrative",
         "story": "Some text", "publication": "Class test"}


class RecordTests(AppTestCase):
    def test_add_edit_delete(self):
        created = self.client.post("/api/records/stories", json=STORY, headers=HEADERS)
        self.assertEqual(created.status_code, 201)
        url = f"/api/records/stories/{created.get_json()['id']}"
        edited = self.client.put(url, json={**STORY, "title": "Changed"}, headers=HEADERS)
        self.assertEqual(edited.status_code, 200)
        self.assertEqual(self.client.delete(url, headers=HEADERS).status_code, 200)
        self.assertEqual(self.client.delete(url, headers=HEADERS).status_code, 404)

    def test_required_fields(self):
        reply = self.client.post("/api/records/stories", json={}, headers=HEADERS)
        self.assertEqual(reply.status_code, 400)
        self.assertIn("title", reply.get_json()["errors"])

    def test_bad_url_rejected(self):
        source = {"title": "x", "publisher": "y", "url": "javascript:alert(1)"}
        self.assertEqual(self.client.post("/api/records/sources", json=source, headers=HEADERS).status_code, 400)

    def test_duplicate_category(self):
        reply = self.client.post("/api/records/categories", json={"name": "Mosque"}, headers=HEADERS)
        self.assertEqual(reply.status_code, 400)

    def test_outside_requests_blocked(self):
        self.assertEqual(self.client.post("/api/records/stories", json=STORY).status_code, 403)
        self.assertEqual(self.client.get("/", headers={"Host": "evil.example"}).status_code, 403)

    def test_fake_picture_rejected(self):
        data = {"file": (io.BytesIO(b"not a picture"), "a.jpg")}
        self.assertEqual(self.client.post("/api/upload", data=data, headers=HEADERS).status_code, 400)

    def test_every_page_address_answers(self):
        for url in ("/", "/api/meta", "/api/dashboard", "/api/places", "/api/stories", "/api/timeline",
                    "/api/gallery", "/api/references", "/api/search?q=fort", "/api/detail/places/1"):
            self.assertEqual(self.client.get(url).status_code, 200, url)

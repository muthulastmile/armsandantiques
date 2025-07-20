# Gallery

## Albums

`GET /albums/` returns list of albums.

**Query parameters**

 - `similar_to` - id of album to which albums should be similar to (optional)
 - `limit` - number of albums to display (default: `15`)
 - `offset` - number of albums to skip (default: `0`)
 
**Response** 200 OK

```json
[
  {
    "name": "Album 1",
    "slug": "album-1",
    "main_image": "http://example.com/media/gallery/5e323cda-20cf-11e9-a03c-720005f826b0.jpg",
    "number_of_photos": 10
  },
  {
    "name": "Album 2",
    "slug": "album-2",
    "main_image": "http://example.com/media/gallery/79437ebc-20d4-11e9-abca-720005f826b0.jpg",
    "number_of_photos": 15
  }
]
```

## Photos

`GET /albums/<album_slug>/` returns list of photos in the album.

**Response** 200 OK

```json
{
  "name": "Album 1",
  "slug": "album-1",
  "description": "<p>Lorem ipusm...</p>",
  "cover_medium": "http://localhost:8000/media/thumbs/gallery/720005f826b0.7fd77774800d.jpg",
  "photos": [
    {
      "id": 1,
      "image_large": "http://localhost:8000/media/thumbs/gallery/5e372498.5e372498.jpg"
    },
    {
      "id": 2,
      "image_large": "http://localhost:8000/media/thumbs/gallery/5e372498.5e372498.jpg"
    }
  ]
}
```

**Query parameters**

 - `limit` - number of photos to display (default: `15`)
 - `offset` - number of photos to skip (default: `0`)

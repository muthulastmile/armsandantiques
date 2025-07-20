# Catalog

## Regions

`GET /regions/` returns list of regions which have at least one attached product.

**Query parameters**

 - `catalog_type` - shows only regions related to certain type of catalog
 which can be ether `for_sale` or `sold`

**Response** 200 OK

```json
[
  {
    "id": 1,
    "name": "India",
    "slug": "india",
    "main_page_image": "http://example.com/media/regions/4f20b7c2-1c9b-11e9-ad72-720005f826b0.jpg"
  },
  {
    "id": 2,
    "name": "Europe",
    "slug": "europe",
    "main_page_image": "http://example.com/media/regions/c0e4a46d-e77b-4323-950b-d8f6e5a6d3ba.jpg"
  }
]
```

## Regions with featured products

`GET /regions/with-products/` returns list of regions and one random product. To reduce
 database queries please make sure you use this method only in cases when you really
 need the attached products.

**Query parameters**

 - `catalog_type` - shows only regions related to certain type of catalog
 which can be ether `for_sale` or `sold`


**Response** 200 OK

```json
[
  {
    "id": 1,
    "name": "Region",
    "slug": "region",
    "main_page_image": "http://example.com/media/regions/4f20b7c2-1c9b-11e9-ad72-720005f826b0.jpg",
    "product": {
      "id": 2,
      "uid": "RS2",
      "name": "Product 2",
      "slug": "product-2",
      "image_original": "http://example.com/media/thumbs/products/zs/VazxdCkzEemF7wASCcVanQ.92a9d85d6a02.png",
      "image_medium": "http://example.com/media/thumbs/products/zs/VazxdCkzEemF7wASCcVanQ.7e7669ee9e4c.jpg",
      "image_large": "http://example.com/media/thumbs/products/zs/VazxdCkzEemF7wASCcVanQ.92a9d85d6a02.jpg",
      "status": "not_for_sale",
      "price": 100,
      "featured_in_region": true,
      "featured_in_type": true,
      "product_type": "swords",
      "region": "india",
      "date_added": "2019-01-20T13:08:28+03:00"
    }
  }
]
```

## Product types

`GET /product-types/` returns list of product types which have at least one attached product.

**Query parameters**

 - `catalog_type` - shows only types related to certain type of catalog
 which can be ether `for_sale` or `sold`

**Response** 200 OK

```json
[
  {
    "id": 1,
    "name": "Swords",
    "slug": "swords",
    "display_on_main_page": "with_products",
    "main_page_image": "http://example.com/media/product-types/3bdde4a0-1d13-11e9-9a56-720005f826b0.jpg"
  },
  {
    "id": 2,
    "name": "Islamic Art",
    "slug": "islamic-art",
    "display_on_main_page": "without_products",
    "main_page_image": null
  },
  {
    "id": 3,
    "name": "Other",
    "slug": "other",
    "display_on_main_page": null,
    "main_page_image": null
  }
]
```

The `display_on_main_page` property controls, where the type should be displayed on
 the main page. It may take the following values:

 - `null` - do not display
 - `with_products` - display type as a large block with products
 - `without_products` - display type on "more categories"


## Product types with featured products

`GET /product-types/with-products/` returns list of product types with 3 random attached
 products which are marked as `featured_in_type`. To reduce database queries please make
 sure you use this method only in cases when you really need a list of attached products.

**Query parameters**

 - `catalog_type` - shows only regions related to certain type of catalog
 which can be ether `for_sale` or `sold`

**Response** 200 OK

```json
[
  {
    "id": 1,
    "name": "Swords",
    "slug": "swords",
    "display_on_main_page": "with_products",
    "main_page_image": "http://example.com/media/product-types/3bdde4a0-1d13-11e9-9a56-720005f826b0.jpg",
    "products": [
      {
        "id": 2,
        "uid": "RS2",
        "name": "Product 2",
        "slug": "product-2",
        "image_original": "http://example.com/media/thumbs/products/zs/VazxdCkzEemF7wASCcVanQ.92a9d85d6a02.png",
        "image_medium": "http://example.com/media/thumbs/products/zs/VazxdCkzEemF7wASCcVanQ.7e7669ee9e4c.jpg",
        "image_large": "http://example.com/media/thumbs/products/zs/VazxdCkzEemF7wASCcVanQ.92a9d85d6a02.jpg",
        "hero_image_original": "http://example.com/media/products/5/8ZNnFFrNEemW5WxACJQU5g.jpg",
        "hero_image_medium": "http://example.com/media/thumbs/products/5/8ZNnFFrNEemW5WxACJQU5g.01dedd0adddd.jpg",
        "hero_image_large": "http://example.com/media/thumbs/products/5/8ZNnFFrNEemW5WxACJQU5g.8723d43d3d04.jpg",
        "status": "not_for_sale",
        "price": 100,
        "featured_in_region": true,
        "featured_in_type": true,
        "product_type": "swords",
        "region": "india",
        "date_added": "2019-01-20T13:08:28+03:00"
      }
    ]
  }
]
```

## Products

`GET /products/` returns list of all for sale and sold products.

`GET /products/for-sale/` returns list of products which are for sale.

`GET /products/sold/` returns list of products that have been sold.

**Query params**

 - `limit` - number of products to display (default: `15`)
 - `offset` - number of products to skip (default: `0`)
 - `search` - string to search in products names and descriptions (optional)
 - `region` - region slug to filter (optional)
 - `type` - product type slug to filter (optional)
 - `sort_by` - sort by field, (possible values: `rand`, `date_created`,
   `-date_created`, default: `-date_created`)
 - `exclude` - id of product which should be excluded from the list

**Response** 200 OK

```json
[
  {
    "id": 2,
    "uid": "RP2",
    "name": "Product 2",
    "slug": "product-2",
    "image_original": "http://example.com/media/thumbs/products/zs/VazxdCkzEemF7wASCcVanQ.92a9d85d6a02.png",
    "image_medium": "http://example.com/media/thumbs/products/zs/VazxdCkzEemF7wASCcVanQ.7e7669ee9e4c.jpg",
    "image_large": "http://example.com/media/thumbs/products/zs/VazxdCkzEemF7wASCcVanQ.92a9d85d6a02.jpg",
    "hero_image_original": "http://example.com/media/products/5/8ZNnFFrNEemW5WxACJQU5g.jpg",
    "hero_image_medium": "http://example.com/media/thumbs/products/5/8ZNnFFrNEemW5WxACJQU5g.01dedd0adddd.jpg",
    "hero_image_large": "http://example.com/media/thumbs/products/5/8ZNnFFrNEemW5WxACJQU5g.8723d43d3d04.jpg",
    "status": "not_for_sale",
    "price": null,
    "featured_in_region": true,
    "featured_in_type": true,
    "product_type": "swords",
    "region": "india",
    "date_added": "2019-01-20T13:08:28+03:00"
  },
  {
    "id": 1,
    "uid": "RP1",
    "name": "Product 1",
    "slug": "product-1",
    "image_original": "http://example.com/media/thumbs/products/zs/VazxdCkzEemF7wASCcVanQ.92a9d85d6a02.png",
    "image_medium": "http://example.com/media/thumbs/products/zs/VazxdCkzEemF7wASCcVanQ.7e7669ee9e4c.jpg",
    "image_large": "http://example.com/media/thumbs/products/zs/VazxdCkzEemF7wASCcVanQ.92a9d85d6a02.jpg",
    "hero_image_original": "http://example.com/media/products/5/8ZNnFFrNEemW5WxACJQU5g.jpg",
    "hero_image_medium": "http://example.com/media/thumbs/products/5/8ZNnFFrNEemW5WxACJQU5g.01dedd0adddd.jpg",
    "hero_image_large": "http://example.com/media/thumbs/products/5/8ZNnFFrNEemW5WxACJQU5g.8723d43d3d04.jpg",
    "status": "enabled",
    "price": 3000,
    "featured_in_region": false,
    "featured_in_type": false,
    "product_type": "swords",
    "region": "india",
    "date_added": "2019-01-20T13:08:28+03:00"
  }
]
```

## Get Product

`GET /products/<slug>/` returns all related info about product.

**Response** 200 OK

```json
{
  "id": 1,
  "uid": "RP1",
  "name": "Product 1",
  "slug": "product-1",
  "status": "enabled",
  "image_original": "http://example.com/media/thumbs/products/zs/VazxdCkzEemF7wASCcVanQ.92a9d85d6a02.png",
  "image_medium": "http://example.com/media/thumbs/products/zs/VazxdCkzEemF7wASCcVanQ.7e7669ee9e4c.jpg",
  "image_large": "http://example.com/media/thumbs/products/zs/VazxdCkzEemF7wASCcVanQ.92a9d85d6a02.jpg",
  "hero_image_original": "http://example.com/media/products/5/8ZNnFFrNEemW5WxACJQU5g.jpg",
  "hero_image_medium": "http://example.com/media/thumbs/products/5/8ZNnFFrNEemW5WxACJQU5g.01dedd0adddd.jpg",
  "hero_image_large": "http://example.com/media/thumbs/products/5/8ZNnFFrNEemW5WxACJQU5g.8723d43d3d04.jpg",
  "price": 3000,
  "featured_in_region": false,
  "featured_in_type": false,
  "fb_image": null,
  "tw_image": null,
  "vk_image": null,
  "date_added": "2019-01-20T13:08:28+03:00",
  "product_type": "swords",
  "region": "india",
  "description": "<p>Lorem ipsum...</p>",
  "images": [
    {
      "image_large": "http://example.com/media/products/940a89fa-1d16-11e9-9a56-720005f826b0.jpg"
    },
    {
      "image_large": "http://example.com/media/products/bee2b7f9-617f-40ca-a085-523d87f893ce.jpg"
    }
  ],
  "properties": [
    {
      "name": "Weight",
      "value": "100 g"
    },
    {
      "name": "Height",
      "value": "100 cm"
    }
  ],
  "video_embed_url": "https://www.youtube.com/embed/ytpRnRke6I0"
}
```

## Product statuses

 - `enabled`
 - `on_hold`
 - `sold`
 - `not_for_sale`
 - `price_on_request`
 - `disabled`

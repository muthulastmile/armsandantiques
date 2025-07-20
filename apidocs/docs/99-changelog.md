# Changelog

## 04-07-2019

- New fields added to [product list](#products) and [product detail](#get-product): 
  `hero_image_original`, `hero_image_medium`, `hero_image_large` 

## 09-04-2019

 - `video_embed_url` has been added to the product info
 - a new endpoint [app config](#app-config) has been added to get
   dynamic configuration  

## 26-02-2019

 - add `original_image` field into the product object which contains
   original image (usually PNG) to display on the slider on the main page

## 15-02-2019

 - add `_error_code` parameter to [execute payment](#execute-payment)
   method to simulate and test erroneous situations

## 14-02-2019

 - `approval_url` has been added into [create-payment](#create-payment) response
   for manual approval

## 06-02-2019

 - Added a couple new parameters into the [products](#products) query:
   `sort_by` and `exclude`
 - Images in [products](#products) and [gallery](#gallery) now have different
   size
 - The `region` and `product_type` fields in [product](#get-product) are now
   slugs (instead of ids)

## 27-01-2019

 - In [product](#get-product) the `description_blocks` has been replaced
   by `description` which now contains full HTML description
 - In [pages](#static-pages) the `content_block` field has been replaced
   by `content` which now contains full HTML content

## 26-01-2019

 - Added `slug` field intro [products](#products)
 - `slug` is now used to get [product details](#get-product)
 - Added [mailchimp](#mailchimp) subscription API

## 25-01-2019

 - Added `catalog_type` parameter to [regions](#regions) and [product types](#product-types) lists
 - The `type` and `region` params in [products](#products) now accept slugs instead of ids

## 22-01-2019

 - The `date_added` field has been added to product list
 - Added [PayPal integration](#paypal-integration)

## 21-01-2019

 - Product field has been renamed: `show_on_region` → `featured_in_region`
 - Product field has been renamed: `show_on_type` → `featured_in_type`
 - New endpoint: [Product types with featured products](#product-types-with-featured-products)
 - New endpoint: [Regions with featured products](#regions-with-featured-products)

## 20-01-2019

 - Initial release

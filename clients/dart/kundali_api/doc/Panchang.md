# kundali_api.model.Panchang

## Load the model package
```dart
import 'package:kundali_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**date** | [**DateTime**](DateTime.md) |  | 
**latitude** | **num** |  | 
**longitude** | **num** |  | 
**tzName** | **String** |  | 
**settings** | [**PanchangSettings**](PanchangSettings.md) |  | 
**sunrise** | [**DateTime**](DateTime.md) |  | 
**sunset** | [**DateTime**](DateTime.md) |  | 
**nextSunrise** | [**DateTime**](DateTime.md) |  | 
**moonrise** | [**DateTime**](DateTime.md) |  | 
**moonset** | [**DateTime**](DateTime.md) |  | 
**vara** | **int** | 1 = Sunday (Ravivara) | 
**varaLord** | [**Planet**](Planet.md) |  | 
**paksha** | **String** | At sunrise | 
**tithis** | [**List<PanchangSpan>**](PanchangSpan.md) |  | [default to const []]
**nakshatras** | [**List<PanchangSpan>**](PanchangSpan.md) |  | [default to const []]
**yogas** | [**List<PanchangSpan>**](PanchangSpan.md) |  | [default to const []]
**karanas** | [**List<PanchangSpan>**](PanchangSpan.md) |  | [default to const []]
**region** | **String** | GeoNames region used, e.g. \"IN.36\" (Uttar Pradesh) | 
**month** | [**LunarMonth**](LunarMonth.md) | Month in the system used (see month_system_reason) | 
**monthAmanta** | [**LunarMonth**](LunarMonth.md) |  | 
**monthPurnimanta** | [**LunarMonth**](LunarMonth.md) |  | 
**monthSystemReason** | **String** | user preference, the place's region, or Amanta when the region is unknown | 
**rahuKaal** | [**TimeWindow**](TimeWindow.md) |  | 
**yamaganda** | [**TimeWindow**](TimeWindow.md) |  | 
**gulikaKaal** | [**TimeWindow**](TimeWindow.md) |  | 
**abhijitMuhurat** | [**TimeWindow**](TimeWindow.md) |  | 
**abhijitAuspicious** | **bool** | False on Wednesdays when the exception is on | 
**brahmaMuhurat** | [**TimeWindow**](TimeWindow.md) |  | 

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)



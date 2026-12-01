# kundali_api.model.ChartPreviewIn

## Load the model package
```dart
import 'package:kundali_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**birth** | [**BirthDetails**](BirthDetails.md) |  | 
**settings** | [**ChartSettings**](ChartSettings.md) |  | [optional] 
**vargaMethods** | [**VargaMethods**](VargaMethods.md) |  | [optional] 
**dashaSettings** | [**DashaSettings**](DashaSettings.md) |  | [optional] 
**panchangSettings** | [**PanchangSettings**](PanchangSettings.md) | Sunrise definition and month system (ayanamsa follows `settings`) | [optional] 
**includeDashaTree** | **bool** | Also return the full Vimshottari (3-level) and Yogini trees | [optional] [default to false]
**at** | [**DateTime**](DateTime.md) | Instant for current dasha and transits (default: now, set by the server) | [optional] 

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)



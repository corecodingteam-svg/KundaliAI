# kundali_api.model.DashaBlock

## Load the model package
```dart
import 'package:kundali_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**vimshottariCurrent** | [**CurrentDasha**](CurrentDasha.md) |  | 
**yoginiCurrent** | [**CurrentDasha**](CurrentDasha.md) |  | 
**vimshottariMahadashas** | [**List<DashaPeriod>**](DashaPeriod.md) |  | [default to const []]
**yoginiMahadashas** | [**List<DashaPeriod>**](DashaPeriod.md) |  | [optional] [default to const []]
**vimshottariTree** | [**List<DashaNode>**](DashaNode.md) | Maha > Antar > Pratyantar (only with include_dasha_tree) | [optional] [default to const []]
**yoginiTree** | [**List<DashaNode>**](DashaNode.md) | Maha > Antar (only with include_dasha_tree) | [optional] [default to const []]
**balanceAtBirthYears** | **num** | Years of the first Mahadasha left at birth | 

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)



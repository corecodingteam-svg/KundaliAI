//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

/// Horoscope periods.
class HoroscopePeriod {
  /// Instantiate a new enum with the provided [value].
  const HoroscopePeriod._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const daily = HoroscopePeriod._(r'daily');
  static const weekly = HoroscopePeriod._(r'weekly');
  static const monthly = HoroscopePeriod._(r'monthly');
  static const quarterly = HoroscopePeriod._(r'quarterly');
  static const yearly = HoroscopePeriod._(r'yearly');

  /// List of all possible values in this [enum][HoroscopePeriod].
  static const values = <HoroscopePeriod>[
    daily,
    weekly,
    monthly,
    quarterly,
    yearly,
  ];

  static HoroscopePeriod? fromJson(dynamic value) => HoroscopePeriodTypeTransformer().decode(value);

  static List<HoroscopePeriod> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <HoroscopePeriod>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = HoroscopePeriod.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [HoroscopePeriod] to String,
/// and [decode] dynamic data back to [HoroscopePeriod].
class HoroscopePeriodTypeTransformer {
  factory HoroscopePeriodTypeTransformer() => _instance ??= const HoroscopePeriodTypeTransformer._();

  const HoroscopePeriodTypeTransformer._();

  String encode(HoroscopePeriod data) => data.value;

  /// Decodes a [dynamic value][data] to a HoroscopePeriod.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  HoroscopePeriod? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'daily': return HoroscopePeriod.daily;
        case r'weekly': return HoroscopePeriod.weekly;
        case r'monthly': return HoroscopePeriod.monthly;
        case r'quarterly': return HoroscopePeriod.quarterly;
        case r'yearly': return HoroscopePeriod.yearly;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [HoroscopePeriodTypeTransformer] instance.
  static HoroscopePeriodTypeTransformer? _instance;
}


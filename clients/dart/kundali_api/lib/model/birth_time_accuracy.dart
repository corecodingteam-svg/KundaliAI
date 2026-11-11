//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

/// How precisely the birth time is known.
class BirthTimeAccuracy {
  /// Instantiate a new enum with the provided [value].
  const BirthTimeAccuracy._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const exact = BirthTimeAccuracy._(r'exact');
  static const approx15min = BirthTimeAccuracy._(r'approx_15min');
  static const approx1hr = BirthTimeAccuracy._(r'approx_1hr');
  static const unknown = BirthTimeAccuracy._(r'unknown');

  /// List of all possible values in this [enum][BirthTimeAccuracy].
  static const values = <BirthTimeAccuracy>[
    exact,
    approx15min,
    approx1hr,
    unknown,
  ];

  static BirthTimeAccuracy? fromJson(dynamic value) => BirthTimeAccuracyTypeTransformer().decode(value);

  static List<BirthTimeAccuracy> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <BirthTimeAccuracy>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = BirthTimeAccuracy.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [BirthTimeAccuracy] to String,
/// and [decode] dynamic data back to [BirthTimeAccuracy].
class BirthTimeAccuracyTypeTransformer {
  factory BirthTimeAccuracyTypeTransformer() => _instance ??= const BirthTimeAccuracyTypeTransformer._();

  const BirthTimeAccuracyTypeTransformer._();

  String encode(BirthTimeAccuracy data) => data.value;

  /// Decodes a [dynamic value][data] to a BirthTimeAccuracy.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  BirthTimeAccuracy? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'exact': return BirthTimeAccuracy.exact;
        case r'approx_15min': return BirthTimeAccuracy.approx15min;
        case r'approx_1hr': return BirthTimeAccuracy.approx1hr;
        case r'unknown': return BirthTimeAccuracy.unknown;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [BirthTimeAccuracyTypeTransformer] instance.
  static BirthTimeAccuracyTypeTransformer? _instance;
}


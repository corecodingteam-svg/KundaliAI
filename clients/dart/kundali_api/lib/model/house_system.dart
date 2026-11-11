//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

/// Supported house systems.
class HouseSystem {
  /// Instantiate a new enum with the provided [value].
  const HouseSystem._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const wholeSign = HouseSystem._(r'whole_sign');
  static const equal = HouseSystem._(r'equal');
  static const sripati = HouseSystem._(r'sripati');

  /// List of all possible values in this [enum][HouseSystem].
  static const values = <HouseSystem>[
    wholeSign,
    equal,
    sripati,
  ];

  static HouseSystem? fromJson(dynamic value) => HouseSystemTypeTransformer().decode(value);

  static List<HouseSystem> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <HouseSystem>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = HouseSystem.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [HouseSystem] to String,
/// and [decode] dynamic data back to [HouseSystem].
class HouseSystemTypeTransformer {
  factory HouseSystemTypeTransformer() => _instance ??= const HouseSystemTypeTransformer._();

  const HouseSystemTypeTransformer._();

  String encode(HouseSystem data) => data.value;

  /// Decodes a [dynamic value][data] to a HouseSystem.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  HouseSystem? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'whole_sign': return HouseSystem.wholeSign;
        case r'equal': return HouseSystem.equal;
        case r'sripati': return HouseSystem.sripati;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [HouseSystemTypeTransformer] instance.
  static HouseSystemTypeTransformer? _instance;
}


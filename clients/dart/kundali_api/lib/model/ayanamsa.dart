//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

/// Supported sidereal ayanamsas (Swiss Ephemeris modes in engine/ephemeris.py).
class Ayanamsa {
  /// Instantiate a new enum with the provided [value].
  const Ayanamsa._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const lahiri = Ayanamsa._(r'lahiri');
  static const raman = Ayanamsa._(r'raman');
  static const kp = Ayanamsa._(r'kp');
  static const trueChitra = Ayanamsa._(r'true_chitra');

  /// List of all possible values in this [enum][Ayanamsa].
  static const values = <Ayanamsa>[
    lahiri,
    raman,
    kp,
    trueChitra,
  ];

  static Ayanamsa? fromJson(dynamic value) => AyanamsaTypeTransformer().decode(value);

  static List<Ayanamsa> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <Ayanamsa>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = Ayanamsa.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [Ayanamsa] to String,
/// and [decode] dynamic data back to [Ayanamsa].
class AyanamsaTypeTransformer {
  factory AyanamsaTypeTransformer() => _instance ??= const AyanamsaTypeTransformer._();

  const AyanamsaTypeTransformer._();

  String encode(Ayanamsa data) => data.value;

  /// Decodes a [dynamic value][data] to a Ayanamsa.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  Ayanamsa? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'lahiri': return Ayanamsa.lahiri;
        case r'raman': return Ayanamsa.raman;
        case r'kp': return Ayanamsa.kp;
        case r'true_chitra': return Ayanamsa.trueChitra;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [AyanamsaTypeTransformer] instance.
  static AyanamsaTypeTransformer? _instance;
}


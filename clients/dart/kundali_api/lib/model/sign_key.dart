//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

/// Sign keys used in URLs.
class SignKey {
  /// Instantiate a new enum with the provided [value].
  const SignKey._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const aries = SignKey._(r'aries');
  static const taurus = SignKey._(r'taurus');
  static const gemini = SignKey._(r'gemini');
  static const cancer = SignKey._(r'cancer');
  static const leo = SignKey._(r'leo');
  static const virgo = SignKey._(r'virgo');
  static const libra = SignKey._(r'libra');
  static const scorpio = SignKey._(r'scorpio');
  static const sagittarius = SignKey._(r'sagittarius');
  static const capricorn = SignKey._(r'capricorn');
  static const aquarius = SignKey._(r'aquarius');
  static const pisces = SignKey._(r'pisces');

  /// List of all possible values in this [enum][SignKey].
  static const values = <SignKey>[
    aries,
    taurus,
    gemini,
    cancer,
    leo,
    virgo,
    libra,
    scorpio,
    sagittarius,
    capricorn,
    aquarius,
    pisces,
  ];

  static SignKey? fromJson(dynamic value) => SignKeyTypeTransformer().decode(value);

  static List<SignKey> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <SignKey>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = SignKey.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [SignKey] to String,
/// and [decode] dynamic data back to [SignKey].
class SignKeyTypeTransformer {
  factory SignKeyTypeTransformer() => _instance ??= const SignKeyTypeTransformer._();

  const SignKeyTypeTransformer._();

  String encode(SignKey data) => data.value;

  /// Decodes a [dynamic value][data] to a SignKey.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  SignKey? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'aries': return SignKey.aries;
        case r'taurus': return SignKey.taurus;
        case r'gemini': return SignKey.gemini;
        case r'cancer': return SignKey.cancer;
        case r'leo': return SignKey.leo;
        case r'virgo': return SignKey.virgo;
        case r'libra': return SignKey.libra;
        case r'scorpio': return SignKey.scorpio;
        case r'sagittarius': return SignKey.sagittarius;
        case r'capricorn': return SignKey.capricorn;
        case r'aquarius': return SignKey.aquarius;
        case r'pisces': return SignKey.pisces;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [SignKeyTypeTransformer] instance.
  static SignKeyTypeTransformer? _instance;
}


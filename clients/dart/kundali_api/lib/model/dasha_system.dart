//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

/// Supported dasha systems.
class DashaSystem {
  /// Instantiate a new enum with the provided [value].
  const DashaSystem._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const vimshottari = DashaSystem._(r'vimshottari');
  static const yogini = DashaSystem._(r'yogini');
  static const chara = DashaSystem._(r'chara');

  /// List of all possible values in this [enum][DashaSystem].
  static const values = <DashaSystem>[
    vimshottari,
    yogini,
    chara,
  ];

  static DashaSystem? fromJson(dynamic value) => DashaSystemTypeTransformer().decode(value);

  static List<DashaSystem> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <DashaSystem>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = DashaSystem.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [DashaSystem] to String,
/// and [decode] dynamic data back to [DashaSystem].
class DashaSystemTypeTransformer {
  factory DashaSystemTypeTransformer() => _instance ??= const DashaSystemTypeTransformer._();

  const DashaSystemTypeTransformer._();

  String encode(DashaSystem data) => data.value;

  /// Decodes a [dynamic value][data] to a DashaSystem.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  DashaSystem? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'vimshottari': return DashaSystem.vimshottari;
        case r'yogini': return DashaSystem.yogini;
        case r'chara': return DashaSystem.chara;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [DashaSystemTypeTransformer] instance.
  static DashaSystemTypeTransformer? _instance;
}


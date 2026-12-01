//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class ChartImagePreviewIn {
  /// Returns a new [ChartImagePreviewIn] instance.
  ChartImagePreviewIn({
    required this.birth,
    this.settings,
    this.vargaMethods,
    this.division = 1,
    this.style,
    this.theme,
    this.degrees = false,
    this.format,
    this.scale = 1,
  });

  BirthDetails birth;

  ///
  /// Please note: This property should have been non-nullable! Since the specification file
  /// does not include a default value (using the "default:" property), however, the generated
  /// source code must fall back to having a nullable type.
  /// Consider adding a "default:" property in the specification file to hide this note.
  ///
  ChartSettings? settings;

  ///
  /// Please note: This property should have been non-nullable! Since the specification file
  /// does not include a default value (using the "default:" property), however, the generated
  /// source code must fall back to having a nullable type.
  /// Consider adding a "default:" property in the specification file to hide this note.
  ///
  VargaMethods? vargaMethods;

  /// 1, 2, 3, 4, 7, 9, 10, 12, 16, 20, 24, 27, 30, 40, 45 or 60
  int division;

  ChartImagePreviewInStyleEnum? style;

  ChartImagePreviewInThemeEnum? theme;

  bool degrees;

  ChartImagePreviewInFormatEnum? format;

  /// PNG scale (1x, 2x, 3x)
  ///
  /// Minimum value: 1
  /// Maximum value: 3
  int scale;

  @override
  bool operator ==(Object other) => identical(this, other) || other is ChartImagePreviewIn &&
    other.birth == birth &&
    other.settings == settings &&
    other.vargaMethods == vargaMethods &&
    other.division == division &&
    other.style == style &&
    other.theme == theme &&
    other.degrees == degrees &&
    other.format == format &&
    other.scale == scale;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (birth.hashCode) +
    (settings == null ? 0 : settings!.hashCode) +
    (vargaMethods == null ? 0 : vargaMethods!.hashCode) +
    (division.hashCode) +
    (style == null ? 0 : style!.hashCode) +
    (theme == null ? 0 : theme!.hashCode) +
    (degrees.hashCode) +
    (format == null ? 0 : format!.hashCode) +
    (scale.hashCode);

  @override
  String toString() => 'ChartImagePreviewIn[birth=$birth, settings=$settings, vargaMethods=$vargaMethods, division=$division, style=$style, theme=$theme, degrees=$degrees, format=$format, scale=$scale]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'birth'] = this.birth;
    if (this.settings != null) {
      json[r'settings'] = this.settings;
    } else {
      json[r'settings'] = null;
    }
    if (this.vargaMethods != null) {
      json[r'varga_methods'] = this.vargaMethods;
    } else {
      json[r'varga_methods'] = null;
    }
      json[r'division'] = this.division;
    if (this.style != null) {
      json[r'style'] = this.style;
    } else {
      json[r'style'] = null;
    }
    if (this.theme != null) {
      json[r'theme'] = this.theme;
    } else {
      json[r'theme'] = null;
    }
      json[r'degrees'] = this.degrees;
    if (this.format != null) {
      json[r'format'] = this.format;
    } else {
      json[r'format'] = null;
    }
      json[r'scale'] = this.scale;
    return json;
  }

  /// Returns a new [ChartImagePreviewIn] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static ChartImagePreviewIn? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "ChartImagePreviewIn[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "ChartImagePreviewIn[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return ChartImagePreviewIn(
        birth: BirthDetails.fromJson(json[r'birth'])!,
        settings: ChartSettings.fromJson(json[r'settings']),
        vargaMethods: VargaMethods.fromJson(json[r'varga_methods']),
        division: mapValueOfType<int>(json, r'division') ?? 1,
        style: ChartImagePreviewInStyleEnum.fromJson(json[r'style']),
        theme: ChartImagePreviewInThemeEnum.fromJson(json[r'theme']),
        degrees: mapValueOfType<bool>(json, r'degrees') ?? false,
        format: ChartImagePreviewInFormatEnum.fromJson(json[r'format']),
        scale: mapValueOfType<int>(json, r'scale') ?? 1,
      );
    }
    return null;
  }

  static List<ChartImagePreviewIn> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <ChartImagePreviewIn>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = ChartImagePreviewIn.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, ChartImagePreviewIn> mapFromJson(dynamic json) {
    final map = <String, ChartImagePreviewIn>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = ChartImagePreviewIn.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of ChartImagePreviewIn-objects as value to a dart map
  static Map<String, List<ChartImagePreviewIn>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<ChartImagePreviewIn>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = ChartImagePreviewIn.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'birth',
  };
}


class ChartImagePreviewInStyleEnum {
  /// Instantiate a new enum with the provided [value].
  const ChartImagePreviewInStyleEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const north = ChartImagePreviewInStyleEnum._(r'north');
  static const south = ChartImagePreviewInStyleEnum._(r'south');

  /// List of all possible values in this [enum][ChartImagePreviewInStyleEnum].
  static const values = <ChartImagePreviewInStyleEnum>[
    north,
    south,
  ];

  static ChartImagePreviewInStyleEnum? fromJson(dynamic value) => ChartImagePreviewInStyleEnumTypeTransformer().decode(value);

  static List<ChartImagePreviewInStyleEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <ChartImagePreviewInStyleEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = ChartImagePreviewInStyleEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [ChartImagePreviewInStyleEnum] to String,
/// and [decode] dynamic data back to [ChartImagePreviewInStyleEnum].
class ChartImagePreviewInStyleEnumTypeTransformer {
  factory ChartImagePreviewInStyleEnumTypeTransformer() => _instance ??= const ChartImagePreviewInStyleEnumTypeTransformer._();

  const ChartImagePreviewInStyleEnumTypeTransformer._();

  String encode(ChartImagePreviewInStyleEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a ChartImagePreviewInStyleEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  ChartImagePreviewInStyleEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'north': return ChartImagePreviewInStyleEnum.north;
        case r'south': return ChartImagePreviewInStyleEnum.south;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [ChartImagePreviewInStyleEnumTypeTransformer] instance.
  static ChartImagePreviewInStyleEnumTypeTransformer? _instance;
}



class ChartImagePreviewInThemeEnum {
  /// Instantiate a new enum with the provided [value].
  const ChartImagePreviewInThemeEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const light = ChartImagePreviewInThemeEnum._(r'light');
  static const dark = ChartImagePreviewInThemeEnum._(r'dark');

  /// List of all possible values in this [enum][ChartImagePreviewInThemeEnum].
  static const values = <ChartImagePreviewInThemeEnum>[
    light,
    dark,
  ];

  static ChartImagePreviewInThemeEnum? fromJson(dynamic value) => ChartImagePreviewInThemeEnumTypeTransformer().decode(value);

  static List<ChartImagePreviewInThemeEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <ChartImagePreviewInThemeEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = ChartImagePreviewInThemeEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [ChartImagePreviewInThemeEnum] to String,
/// and [decode] dynamic data back to [ChartImagePreviewInThemeEnum].
class ChartImagePreviewInThemeEnumTypeTransformer {
  factory ChartImagePreviewInThemeEnumTypeTransformer() => _instance ??= const ChartImagePreviewInThemeEnumTypeTransformer._();

  const ChartImagePreviewInThemeEnumTypeTransformer._();

  String encode(ChartImagePreviewInThemeEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a ChartImagePreviewInThemeEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  ChartImagePreviewInThemeEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'light': return ChartImagePreviewInThemeEnum.light;
        case r'dark': return ChartImagePreviewInThemeEnum.dark;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [ChartImagePreviewInThemeEnumTypeTransformer] instance.
  static ChartImagePreviewInThemeEnumTypeTransformer? _instance;
}



class ChartImagePreviewInFormatEnum {
  /// Instantiate a new enum with the provided [value].
  const ChartImagePreviewInFormatEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const svg = ChartImagePreviewInFormatEnum._(r'svg');
  static const png = ChartImagePreviewInFormatEnum._(r'png');

  /// List of all possible values in this [enum][ChartImagePreviewInFormatEnum].
  static const values = <ChartImagePreviewInFormatEnum>[
    svg,
    png,
  ];

  static ChartImagePreviewInFormatEnum? fromJson(dynamic value) => ChartImagePreviewInFormatEnumTypeTransformer().decode(value);

  static List<ChartImagePreviewInFormatEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <ChartImagePreviewInFormatEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = ChartImagePreviewInFormatEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [ChartImagePreviewInFormatEnum] to String,
/// and [decode] dynamic data back to [ChartImagePreviewInFormatEnum].
class ChartImagePreviewInFormatEnumTypeTransformer {
  factory ChartImagePreviewInFormatEnumTypeTransformer() => _instance ??= const ChartImagePreviewInFormatEnumTypeTransformer._();

  const ChartImagePreviewInFormatEnumTypeTransformer._();

  String encode(ChartImagePreviewInFormatEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a ChartImagePreviewInFormatEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  ChartImagePreviewInFormatEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'svg': return ChartImagePreviewInFormatEnum.svg;
        case r'png': return ChartImagePreviewInFormatEnum.png;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [ChartImagePreviewInFormatEnumTypeTransformer] instance.
  static ChartImagePreviewInFormatEnumTypeTransformer? _instance;
}



//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class Panchang {
  /// Returns a new [Panchang] instance.
  Panchang({
    required this.date,
    required this.latitude,
    required this.longitude,
    required this.tzName,
    required this.settings,
    required this.sunrise,
    required this.sunset,
    required this.nextSunrise,
    required this.moonrise,
    required this.moonset,
    required this.vara,
    required this.varaLord,
    required this.paksha,
    this.tithis = const [],
    this.nakshatras = const [],
    this.yogas = const [],
    this.karanas = const [],
    required this.region,
    required this.month,
    required this.monthAmanta,
    required this.monthPurnimanta,
    required this.monthSystemReason,
    required this.rahuKaal,
    required this.yamaganda,
    required this.gulikaKaal,
    required this.abhijitMuhurat,
    required this.abhijitAuspicious,
    required this.brahmaMuhurat,
  });

  DateTime date;

  num latitude;

  num longitude;

  String tzName;

  PanchangSettings settings;

  DateTime sunrise;

  DateTime sunset;

  DateTime nextSunrise;

  DateTime? moonrise;

  DateTime? moonset;

  /// 1 = Sunday (Ravivara)
  ///
  /// Minimum value: 1
  /// Maximum value: 7
  int vara;

  Planet varaLord;

  /// At sunrise
  PanchangPakshaEnum paksha;

  List<PanchangSpan> tithis;

  List<PanchangSpan> nakshatras;

  List<PanchangSpan> yogas;

  List<PanchangSpan> karanas;

  /// GeoNames region used, e.g. \"IN.36\" (Uttar Pradesh)
  String? region;

  /// Month in the system used (see month_system_reason)
  LunarMonth month;

  LunarMonth monthAmanta;

  LunarMonth monthPurnimanta;

  /// user preference, the place's region, or Amanta when the region is unknown
  PanchangMonthSystemReasonEnum monthSystemReason;

  TimeWindow rahuKaal;

  TimeWindow yamaganda;

  TimeWindow gulikaKaal;

  TimeWindow abhijitMuhurat;

  /// False on Wednesdays when the exception is on
  bool abhijitAuspicious;

  TimeWindow brahmaMuhurat;

  @override
  bool operator ==(Object other) => identical(this, other) || other is Panchang &&
    other.date == date &&
    other.latitude == latitude &&
    other.longitude == longitude &&
    other.tzName == tzName &&
    other.settings == settings &&
    other.sunrise == sunrise &&
    other.sunset == sunset &&
    other.nextSunrise == nextSunrise &&
    other.moonrise == moonrise &&
    other.moonset == moonset &&
    other.vara == vara &&
    other.varaLord == varaLord &&
    other.paksha == paksha &&
    _deepEquality.equals(other.tithis, tithis) &&
    _deepEquality.equals(other.nakshatras, nakshatras) &&
    _deepEquality.equals(other.yogas, yogas) &&
    _deepEquality.equals(other.karanas, karanas) &&
    other.region == region &&
    other.month == month &&
    other.monthAmanta == monthAmanta &&
    other.monthPurnimanta == monthPurnimanta &&
    other.monthSystemReason == monthSystemReason &&
    other.rahuKaal == rahuKaal &&
    other.yamaganda == yamaganda &&
    other.gulikaKaal == gulikaKaal &&
    other.abhijitMuhurat == abhijitMuhurat &&
    other.abhijitAuspicious == abhijitAuspicious &&
    other.brahmaMuhurat == brahmaMuhurat;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (date.hashCode) +
    (latitude.hashCode) +
    (longitude.hashCode) +
    (tzName.hashCode) +
    (settings.hashCode) +
    (sunrise.hashCode) +
    (sunset.hashCode) +
    (nextSunrise.hashCode) +
    (moonrise == null ? 0 : moonrise!.hashCode) +
    (moonset == null ? 0 : moonset!.hashCode) +
    (vara.hashCode) +
    (varaLord.hashCode) +
    (paksha.hashCode) +
    (tithis.hashCode) +
    (nakshatras.hashCode) +
    (yogas.hashCode) +
    (karanas.hashCode) +
    (region == null ? 0 : region!.hashCode) +
    (month.hashCode) +
    (monthAmanta.hashCode) +
    (monthPurnimanta.hashCode) +
    (monthSystemReason.hashCode) +
    (rahuKaal.hashCode) +
    (yamaganda.hashCode) +
    (gulikaKaal.hashCode) +
    (abhijitMuhurat.hashCode) +
    (abhijitAuspicious.hashCode) +
    (brahmaMuhurat.hashCode);

  @override
  String toString() => 'Panchang[date=$date, latitude=$latitude, longitude=$longitude, tzName=$tzName, settings=$settings, sunrise=$sunrise, sunset=$sunset, nextSunrise=$nextSunrise, moonrise=$moonrise, moonset=$moonset, vara=$vara, varaLord=$varaLord, paksha=$paksha, tithis=$tithis, nakshatras=$nakshatras, yogas=$yogas, karanas=$karanas, region=$region, month=$month, monthAmanta=$monthAmanta, monthPurnimanta=$monthPurnimanta, monthSystemReason=$monthSystemReason, rahuKaal=$rahuKaal, yamaganda=$yamaganda, gulikaKaal=$gulikaKaal, abhijitMuhurat=$abhijitMuhurat, abhijitAuspicious=$abhijitAuspicious, brahmaMuhurat=$brahmaMuhurat]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'date'] = _dateFormatter.format(this.date.toUtc());
      json[r'latitude'] = this.latitude;
      json[r'longitude'] = this.longitude;
      json[r'tz_name'] = this.tzName;
      json[r'settings'] = this.settings;
      json[r'sunrise'] = this.sunrise.toUtc().toIso8601String();
      json[r'sunset'] = this.sunset.toUtc().toIso8601String();
      json[r'next_sunrise'] = this.nextSunrise.toUtc().toIso8601String();
    if (this.moonrise != null) {
      json[r'moonrise'] = this.moonrise!.toUtc().toIso8601String();
    } else {
      json[r'moonrise'] = null;
    }
    if (this.moonset != null) {
      json[r'moonset'] = this.moonset!.toUtc().toIso8601String();
    } else {
      json[r'moonset'] = null;
    }
      json[r'vara'] = this.vara;
      json[r'vara_lord'] = this.varaLord;
      json[r'paksha'] = this.paksha;
      json[r'tithis'] = this.tithis;
      json[r'nakshatras'] = this.nakshatras;
      json[r'yogas'] = this.yogas;
      json[r'karanas'] = this.karanas;
    if (this.region != null) {
      json[r'region'] = this.region;
    } else {
      json[r'region'] = null;
    }
      json[r'month'] = this.month;
      json[r'month_amanta'] = this.monthAmanta;
      json[r'month_purnimanta'] = this.monthPurnimanta;
      json[r'month_system_reason'] = this.monthSystemReason;
      json[r'rahu_kaal'] = this.rahuKaal;
      json[r'yamaganda'] = this.yamaganda;
      json[r'gulika_kaal'] = this.gulikaKaal;
      json[r'abhijit_muhurat'] = this.abhijitMuhurat;
      json[r'abhijit_auspicious'] = this.abhijitAuspicious;
      json[r'brahma_muhurat'] = this.brahmaMuhurat;
    return json;
  }

  /// Returns a new [Panchang] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static Panchang? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "Panchang[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "Panchang[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return Panchang(
        date: mapDateTime(json, r'date', r'')!,
        latitude: num.parse('${json[r'latitude']}'),
        longitude: num.parse('${json[r'longitude']}'),
        tzName: mapValueOfType<String>(json, r'tz_name')!,
        settings: PanchangSettings.fromJson(json[r'settings'])!,
        sunrise: mapDateTime(json, r'sunrise', r'')!,
        sunset: mapDateTime(json, r'sunset', r'')!,
        nextSunrise: mapDateTime(json, r'next_sunrise', r'')!,
        moonrise: mapDateTime(json, r'moonrise', r''),
        moonset: mapDateTime(json, r'moonset', r''),
        vara: mapValueOfType<int>(json, r'vara')!,
        varaLord: Planet.fromJson(json[r'vara_lord'])!,
        paksha: PanchangPakshaEnum.fromJson(json[r'paksha'])!,
        tithis: PanchangSpan.listFromJson(json[r'tithis']),
        nakshatras: PanchangSpan.listFromJson(json[r'nakshatras']),
        yogas: PanchangSpan.listFromJson(json[r'yogas']),
        karanas: PanchangSpan.listFromJson(json[r'karanas']),
        region: mapValueOfType<String>(json, r'region'),
        month: LunarMonth.fromJson(json[r'month'])!,
        monthAmanta: LunarMonth.fromJson(json[r'month_amanta'])!,
        monthPurnimanta: LunarMonth.fromJson(json[r'month_purnimanta'])!,
        monthSystemReason: PanchangMonthSystemReasonEnum.fromJson(json[r'month_system_reason'])!,
        rahuKaal: TimeWindow.fromJson(json[r'rahu_kaal'])!,
        yamaganda: TimeWindow.fromJson(json[r'yamaganda'])!,
        gulikaKaal: TimeWindow.fromJson(json[r'gulika_kaal'])!,
        abhijitMuhurat: TimeWindow.fromJson(json[r'abhijit_muhurat'])!,
        abhijitAuspicious: mapValueOfType<bool>(json, r'abhijit_auspicious')!,
        brahmaMuhurat: TimeWindow.fromJson(json[r'brahma_muhurat'])!,
      );
    }
    return null;
  }

  static List<Panchang> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <Panchang>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = Panchang.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, Panchang> mapFromJson(dynamic json) {
    final map = <String, Panchang>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = Panchang.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of Panchang-objects as value to a dart map
  static Map<String, List<Panchang>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<Panchang>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = Panchang.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'date',
    'latitude',
    'longitude',
    'tz_name',
    'settings',
    'sunrise',
    'sunset',
    'next_sunrise',
    'moonrise',
    'moonset',
    'vara',
    'vara_lord',
    'paksha',
    'tithis',
    'nakshatras',
    'yogas',
    'karanas',
    'region',
    'month',
    'month_amanta',
    'month_purnimanta',
    'month_system_reason',
    'rahu_kaal',
    'yamaganda',
    'gulika_kaal',
    'abhijit_muhurat',
    'abhijit_auspicious',
    'brahma_muhurat',
  };
}

/// At sunrise
class PanchangPakshaEnum {
  /// Instantiate a new enum with the provided [value].
  const PanchangPakshaEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const shukla = PanchangPakshaEnum._(r'shukla');
  static const krishna = PanchangPakshaEnum._(r'krishna');

  /// List of all possible values in this [enum][PanchangPakshaEnum].
  static const values = <PanchangPakshaEnum>[
    shukla,
    krishna,
  ];

  static PanchangPakshaEnum? fromJson(dynamic value) => PanchangPakshaEnumTypeTransformer().decode(value);

  static List<PanchangPakshaEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <PanchangPakshaEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = PanchangPakshaEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [PanchangPakshaEnum] to String,
/// and [decode] dynamic data back to [PanchangPakshaEnum].
class PanchangPakshaEnumTypeTransformer {
  factory PanchangPakshaEnumTypeTransformer() => _instance ??= const PanchangPakshaEnumTypeTransformer._();

  const PanchangPakshaEnumTypeTransformer._();

  String encode(PanchangPakshaEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a PanchangPakshaEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  PanchangPakshaEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'shukla': return PanchangPakshaEnum.shukla;
        case r'krishna': return PanchangPakshaEnum.krishna;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [PanchangPakshaEnumTypeTransformer] instance.
  static PanchangPakshaEnumTypeTransformer? _instance;
}


/// user preference, the place's region, or Amanta when the region is unknown
class PanchangMonthSystemReasonEnum {
  /// Instantiate a new enum with the provided [value].
  const PanchangMonthSystemReasonEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const user = PanchangMonthSystemReasonEnum._(r'user');
  static const region = PanchangMonthSystemReasonEnum._(r'region');
  static const default_ = PanchangMonthSystemReasonEnum._(r'default');

  /// List of all possible values in this [enum][PanchangMonthSystemReasonEnum].
  static const values = <PanchangMonthSystemReasonEnum>[
    user,
    region,
    default_,
  ];

  static PanchangMonthSystemReasonEnum? fromJson(dynamic value) => PanchangMonthSystemReasonEnumTypeTransformer().decode(value);

  static List<PanchangMonthSystemReasonEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <PanchangMonthSystemReasonEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = PanchangMonthSystemReasonEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [PanchangMonthSystemReasonEnum] to String,
/// and [decode] dynamic data back to [PanchangMonthSystemReasonEnum].
class PanchangMonthSystemReasonEnumTypeTransformer {
  factory PanchangMonthSystemReasonEnumTypeTransformer() => _instance ??= const PanchangMonthSystemReasonEnumTypeTransformer._();

  const PanchangMonthSystemReasonEnumTypeTransformer._();

  String encode(PanchangMonthSystemReasonEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a PanchangMonthSystemReasonEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  PanchangMonthSystemReasonEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'user': return PanchangMonthSystemReasonEnum.user;
        case r'region': return PanchangMonthSystemReasonEnum.region;
        case r'default': return PanchangMonthSystemReasonEnum.default_;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [PanchangMonthSystemReasonEnumTypeTransformer] instance.
  static PanchangMonthSystemReasonEnumTypeTransformer? _instance;
}



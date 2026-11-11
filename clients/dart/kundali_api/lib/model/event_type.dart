//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

/// Fixed life-event taxonomy (CLAUDE.md Step 12).
class EventType {
  /// Instantiate a new enum with the provided [value].
  const EventType._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const marriage = EventType._(r'marriage');
  static const engagement = EventType._(r'engagement');
  static const divorce = EventType._(r'divorce');
  static const childbirth = EventType._(r'childbirth');
  static const firstJob = EventType._(r'first_job');
  static const jobChange = EventType._(r'job_change');
  static const promotion = EventType._(r'promotion');
  static const jobLoss = EventType._(r'job_loss');
  static const businessStart = EventType._(r'business_start');
  static const relocation = EventType._(r'relocation');
  static const foreignTravel = EventType._(r'foreign_travel');
  static const propertyPurchase = EventType._(r'property_purchase');
  static const vehiclePurchase = EventType._(r'vehicle_purchase');
  static const educationMilestone = EventType._(r'education_milestone');
  static const majorIllness = EventType._(r'major_illness');
  static const surgery = EventType._(r'surgery');
  static const accident = EventType._(r'accident');
  static const deathOfParent = EventType._(r'death_of_parent');
  static const financialGain = EventType._(r'financial_gain');
  static const financialLoss = EventType._(r'financial_loss');
  static const legalCase = EventType._(r'legal_case');
  static const spiritualInitiation = EventType._(r'spiritual_initiation');
  static const other = EventType._(r'other');

  /// List of all possible values in this [enum][EventType].
  static const values = <EventType>[
    marriage,
    engagement,
    divorce,
    childbirth,
    firstJob,
    jobChange,
    promotion,
    jobLoss,
    businessStart,
    relocation,
    foreignTravel,
    propertyPurchase,
    vehiclePurchase,
    educationMilestone,
    majorIllness,
    surgery,
    accident,
    deathOfParent,
    financialGain,
    financialLoss,
    legalCase,
    spiritualInitiation,
    other,
  ];

  static EventType? fromJson(dynamic value) => EventTypeTypeTransformer().decode(value);

  static List<EventType> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <EventType>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = EventType.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [EventType] to String,
/// and [decode] dynamic data back to [EventType].
class EventTypeTypeTransformer {
  factory EventTypeTypeTransformer() => _instance ??= const EventTypeTypeTransformer._();

  const EventTypeTypeTransformer._();

  String encode(EventType data) => data.value;

  /// Decodes a [dynamic value][data] to a EventType.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  EventType? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'marriage': return EventType.marriage;
        case r'engagement': return EventType.engagement;
        case r'divorce': return EventType.divorce;
        case r'childbirth': return EventType.childbirth;
        case r'first_job': return EventType.firstJob;
        case r'job_change': return EventType.jobChange;
        case r'promotion': return EventType.promotion;
        case r'job_loss': return EventType.jobLoss;
        case r'business_start': return EventType.businessStart;
        case r'relocation': return EventType.relocation;
        case r'foreign_travel': return EventType.foreignTravel;
        case r'property_purchase': return EventType.propertyPurchase;
        case r'vehicle_purchase': return EventType.vehiclePurchase;
        case r'education_milestone': return EventType.educationMilestone;
        case r'major_illness': return EventType.majorIllness;
        case r'surgery': return EventType.surgery;
        case r'accident': return EventType.accident;
        case r'death_of_parent': return EventType.deathOfParent;
        case r'financial_gain': return EventType.financialGain;
        case r'financial_loss': return EventType.financialLoss;
        case r'legal_case': return EventType.legalCase;
        case r'spiritual_initiation': return EventType.spiritualInitiation;
        case r'other': return EventType.other;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [EventTypeTypeTransformer] instance.
  static EventTypeTypeTransformer? _instance;
}

